# Playwright Test Verifier MCP Tool

A Model Context Protocol (MCP) tool that uses AI to verify Playwright test scripts against natural language scenarios. This tool provides intelligent analysis and feedback on test coverage, implementation quality, and potential improvements.

## 🎯 Purpose

This tool bridges the gap between natural language test requirements and actual Playwright test implementations by:

- **Analyzing test scripts** against described scenarios
- **Identifying missing functionality** or incomplete implementations
- **Providing detailed feedback** with specific suggestions for improvement
- **Ensuring test coverage** matches the intended user flows

## 🚀 Features

- **AI-Powered Analysis**: Uses Groq LLM for intelligent test verification
- **Structured Output**: Returns detailed JSON responses with status, summary, and issues
- **MCP Integration**: Works seamlessly with MCP-compatible clients
- **Environment Management**: Virtual environment setup for dependency isolation
- **API Key Management**: Secure handling of Groq API credentials

## 📋 Prerequisites

- Python 3.9+
- Groq API key (get one at [https://console.groq.com/](https://console.groq.com/))
- MCP-compatible client

## 🛠️ Installation & Setup

### 1. Clone and Navigate
```bash
cd verifier_mcp_tool
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirement.txt
```

### 4. Configure API Key
Create a `.env` file in the project root:
```bash
GROQ_API_KEY=your_groq_api_key_here
```

Or use the setup script:
```bash
python3 ../setup_api_key.py
```

## 🔧 Usage

### MCP Tool Functions

#### 1. `say_hello`
Simple health check function that confirms the tool is working and API key is loaded.

**Example:**
```json
{
  "method": "tools/call",
  "params": {
    "name": "say_hello",
    "arguments": {}
  }
}
```

**Response:**
```json
{
  "result": "Hello, how are you? Groq API key: gsk_..."
}
```

#### 2. `verify`
Main verification function that analyzes Playwright test scripts.

**Parameters:**
- `steps` (string): Natural language description of test scenario
- `test_script` (string): Playwright test script content

**Example:**
```json
{
  "method": "tools/call",
  "params": {
    "name": "verify",
    "arguments": {
      "steps": "1. Navigate to login page\n2. Enter username\n3. Enter password\n4. Click login button\n5. Verify dashboard loads",
      "test_script": "import { test, expect } from '@playwright/test';\n\ntest('login test', async ({ page }) => {\n  await page.goto('/login');\n  await page.fill('#username', 'admin');\n  await page.fill('#password', 'secret');\n  await page.click('button[type=\"submit\"]');\n  await expect(page).toHaveURL('/dashboard');\n});"
    }
  }
}
```

**Response:**
```json
{
  "result": {
    "status": "success",
    "summary": "The script correctly implements the login flow...",
    "issues": []
  }
}
```

### Response Format

The `verify` function returns a structured response with:

- **status**: `"success"` or `"failure"`
- **summary**: 2-4 sentence overview of how well the script matches the scenario
- **issues**: Array of identified problems (empty if status is "success")

Each issue contains:
- `step_number`: Reference to scenario step (e.g., "1", "2a", "login section")
- `type`: Issue category (`missing_functionality`, `wrong_implementation`, `incomplete_coverage`, `quality_issue`, `other`)
- `expected`: What the scenario describes
- `found`: What the script actually does
- `suggestion`: How to fix or improve

## 📁 Project Structure

```
verifier_mcp_tool/
├── README.md              # This file
├── requirement.txt        # Python dependencies
├── mcp_config.json       # MCP configuration
├── mcp_tool_verifier.py  # Main MCP tool implementation
├── verifier.py           # Core verification logic
├── verifier_api.py       # Flask API wrapper (optional)
├── venv/                 # Virtual environment
└── .env                  # Environment variables (create this)
```

## 🔍 Example Analysis

### Input Scenario:
```
1. Navigate to login page
2. Enter username 'admin'
3. Enter password 'secret123'
4. Click login button
5. Verify dashboard page loads successfully
```

### Input Script:
```javascript
import { test, expect } from '@playwright/test';

test('user login flow', async ({ page }) => {
  await page.goto('/login');
  await page.fill('#username', 'admin');
  await page.fill('#password', 'secret123');
  await page.click('button[type="submit"]');
  await expect(page).toHaveURL('/dashboard');
  await expect(page.locator('h1')).toContainText('Dashboard');
});
```

### Output:
```json
{
  "status": "success",
  "summary": "The script correctly implements the user login flow, navigating to the login page, filling in credentials, submitting the form, and verifying the successful login.",
  "issues": []
}
```

## 🛡️ Error Handling

The tool gracefully handles:
- Missing API keys
- Invalid test scripts
- Network connectivity issues
- Malformed input parameters

## 🔧 Configuration

### Environment Variables
- `GROQ_API_KEY`: Your Groq API key (required)
- `GROQ_MODEL`: Model to use (default: "llama3-8b-8192")
- `GROQ_TEMPERATURE`: Model temperature (default: 0.0)

### MCP Configuration
The `mcp_config.json` file contains MCP-specific settings for tool registration and communication.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section below
2. Review the example usage
3. Open an issue on GitHub

## 🔧 Troubleshooting

### Common Issues

**"GROQ_API_KEY not found"**
- Ensure `.env` file exists in project root
- Verify API key format starts with `gsk_`
- Check file permissions

**"Module not found" errors**
- Activate virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirement.txt`
- Check Python path configuration

**MCP connection issues**
- Verify MCP client compatibility
- Check transport configuration
- Ensure proper JSON-RPC formatting

### Debug Mode
Run with debug output:
```bash
source venv/bin/activate
python3 -u mcp_tool_verifier.py
```

## 🎉 Success Indicators

When properly configured, you should see:
- ✅ Virtual environment activated
- ✅ All dependencies installed
- ✅ API key loaded successfully
- ✅ MCP tool responds to `say_hello`
- ✅ `verify` function returns structured analysis

---

**Ready to verify your Playwright tests with AI-powered analysis! 🚀**
