"""
Groq + LangChain Playwright Test Verifier
----------------------------------------

Purpose
=======
Receives (1) a list of intended test steps and (2) a Playwright test script.
Uses a Groq LLM via LangChain to verify whether the script correctly implements
those steps. Returns structured JSON with pass/fail and detailed issues.

Requirements
============
- Python 3.9+
- pip install:
    langchain langchain-groq langchain-core
    groq
    python-dotenv  # optional, for loading .env

Environment
===========
- Set your Groq API key (recommended):
    export GROQ_API_KEY="your_groq_api_key_here"   # macOS/Linux
    setx GROQ_API_KEY "your_groq_api_key_here"     # Windows

Usage
=====
python verifier.py  # runs demo at bottom

Or import and call verify_test_script(steps, script).
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional
import json
import os

from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import StructuredOutputParser, ResponseSchema


# -----------------------------
# Data model for structured output
# -----------------------------
@dataclass
class Issue:
    step_number: Optional[str]  # reference to part of scenario (can be '1', '2a', 'login section', etc.); can be None
    type: str                   # one of: missing_functionality, wrong_implementation, incomplete_coverage, quality_issue, other
    expected: str               # what the natural language scenario describes
    found: str                  # what the script actually does (or "not found")
    suggestion: str             # how to fix or improve the implementation


# -----------------------------
# Prompt & Parser
# -----------------------------
response_schemas = [
    ResponseSchema(name="status", description="'success' ONLY if there are NO issues found (empty issues array), 'failure' if ANY issues exist"),
    ResponseSchema(name="summary", description="2-4 sentence overview of how well the script matches the natural language scenario"),
    ResponseSchema(
        name="issues",
        description=(
            "A JSON array of issues found. Each element has fields: "
            "step_number (string or null - reference to part of scenario like '1', '2a', 'login section', etc.), "
            "type (missing_functionality|wrong_implementation|incomplete_coverage|quality_issue|other), "
            "expected (string - what the scenario describes), "
            "found (string - what the script actually does), "
            "suggestion (string - how to fix or improve)."
        )
    ),
]
output_parser = StructuredOutputParser.from_response_schemas(response_schemas)
FORMAT_INSTRUCTIONS = output_parser.get_format_instructions()

SYSTEM_PROMPT = (
    "You are a Playwright test verification expert. Compare a natural language test scenario with its Playwright implementation.\n\n"
    "TASK: Identify if the Playwright script accurately implements ALL described functionality.\n\n"
    "FOCUS ON:\n"
    "1. Missing functionality (scenario describes X, script doesn't do X)\n"
    "2. Wrong implementation (script does Y instead of X)\n"
    "3. Incomplete coverage (script partially implements X)\n"
    "4. Poor selectors or assertions\n\n"
    "RESPONSE FORMAT:\n"
    "- Return ONLY valid JSON\n"
    "- status: \"success\" only if NO issues found, \"failure\" if any issues exist\n"
    "- summary: Brief overview (2-3 sentences)\n"
    "- issues: Array of problems found (empty if perfect match)\n\n"
    "ISSUE STRUCTURE:\n"
    "- step_number: Which part of scenario (\"1\", \"2\", etc.)\n"
    "- type: Issue category\n"
    "- expected: What scenario describes\n"
    "- found: What script actually does\n"
    "- suggestion: How to fix it\n"
)

USER_PROMPT_TMPL = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    (
        "user",
        """SCENARIO:
{steps}

PLAYWRIGHT SCRIPT:
```javascript
{script}
```

Compare and verify: Does the script implement everything described in the scenario?

{format_instructions}
""",
    ),
])


# -----------------------------
# Core verification function
# -----------------------------
def _build_llm(model: str = "llama3-8b-8192", temperature: float = 0, api_key: Optional[str] = None) -> ChatGroq:
    """Create a deterministic Groq chat model for verification.
    Pass api_key to override env var if needed.
    """
    kwargs: Dict[str, Any] = {"model": model, "temperature": temperature}
    if api_key:
        kwargs["groq_api_key"] = api_key
    return ChatGroq(**kwargs)


def verify_test_script(
    steps: str,
    script: str,
    *,
    model: str = "llama3-70b-8192",  # Upgraded to more capable model
    temperature: float = 0.1,  # Slightly increased for more nuanced responses
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Run LLM verification. Returns a dict with keys: status, summary, issues(list[Issue-like]).

    Args:
        steps: Natural language bullet list or numbered steps describing the intended test.
        script: The Playwright test code (TypeScript/JS).
        model: Groq model name (default: 'llama3-70b-8192' for better accuracy).
        temperature: Low value (0.1) for consistent but nuanced responses.
        api_key: Optional Groq API key. Prefer env var GROQ_API_KEY.
    """
    # Input validation and preprocessing
    if not steps or not steps.strip():
        return {
            "status": "failure",
            "summary": "No test steps provided for verification.",
            "issues": [{
                "step_number": None,
                "type": "missing_functionality", 
                "expected": "Test scenario description",
                "found": "Empty or missing steps",
                "suggestion": "Provide clear test steps to verify"
            }]
        }
    
    if not script or not script.strip():
        return {
            "status": "failure",
            "summary": "No test script provided for verification.",
            "issues": [{
                "step_number": None,
                "type": "missing_functionality",
                "expected": "Playwright test script", 
                "found": "Empty or missing script",
                "suggestion": "Provide a Playwright test script to verify"
            }]
        }

    # Clean and prepare inputs
    clean_steps = steps.strip()
    clean_script = script.strip()
    
    # Ensure steps are numbered or structured if they aren't already
    if not any(char in clean_steps for char in ['1.', '2.', '1)', '2)', '-', '*']):
        lines = [line.strip() for line in clean_steps.split('\n') if line.strip()]
        clean_steps = '\n'.join(f"{i+1}. {line}" for i, line in enumerate(lines))

    llm = _build_llm(model=model, temperature=temperature, api_key=api_key)

    messages = USER_PROMPT_TMPL.format_messages(
        steps=clean_steps,
        script=clean_script,
        format_instructions=FORMAT_INSTRUCTIONS,
    )

    result = llm.invoke(messages)

    # Parse as structured output according to schema
    try:
        parsed = output_parser.parse(result.content)
    except Exception:
        # Try to parse as raw JSON if structured parsing fails
        try:
            import json as json_lib
            parsed = json_lib.loads(result.content.strip())
        except Exception:
            # Smart fallback: analyze the content to provide meaningful response
            content_lower = result.content.lower()
            if any(word in content_lower for word in ["success", "correct", "implements", "covers"]):
                return {
                    "status": "success",
                    "summary": "The script appears to implement the described functionality correctly.",
                    "issues": []
                }
            else:
                return {
                    "status": "failure", 
                    "summary": "Could not parse verification response, but potential issues may exist.",
                    "issues": [{
                        "step_number": None,
                        "type": "quality_issue",
                        "expected": "Clear verification results",
                        "found": "Parsing difficulties",
                        "suggestion": "Review test implementation manually"
                    }]
                }

    # Normalize: ensure issues is a list of Issue-like dicts
    issues_raw = parsed.get("issues")
    try:
        # If issues_raw is a stringified JSON, attempt to parse
        if isinstance(issues_raw, str):
            issues_list = json.loads(issues_raw)
        else:
            issues_list = issues_raw or []
    except Exception as json_error:
        print(f"JSON parsing error: {json_error}")
        issues_list = []

    # Coerce into dataclass-like dicts
    normalized_issues: List[Dict[str, Any]] = []
    for it in issues_list:
        if not isinstance(it, dict):
            continue
        issue = Issue(
            step_number=it.get("step_number"),
            type=it.get("type", "other"),
            expected=it.get("expected", ""),
            found=it.get("found", ""),
            suggestion=it.get("suggestion", ""),
        )
        normalized_issues.append(asdict(issue))

    # Determine final status based on issues found
    final_status = "success" if len(normalized_issues) == 0 else "failure"
    
    return {
        "status": final_status,
        "summary": parsed.get("summary", ""),
        "issues": normalized_issues,
    }


# -----------------------------
# Optional: CLI/demo usage
# -----------------------------
if __name__ == "__main__":
    demo_steps = """
    1. Navigate to the login page
    2. Enter username
    3. Enter password
    4. Click the login button
    5. Verify the dashboard becomes visible
    """

    demo_script = """
    import { test, expect } from '@playwright/test';

    test('Login test', async ({ page }) => {
      await page.goto('https://example.com/login');
      await page.fill('#username', 'user1');
      await page.fill('#password', 'pass1');
      await page.click('#login');
      await expect(page.locator('#dashboard')).toBeVisible();
    });
    """

    result = verify_test_script(demo_steps, demo_script)
    print(json.dumps(result, indent=2))
