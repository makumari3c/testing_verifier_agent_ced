from typing import Any
import httpx
import sys
import os
# Add parent directory to path to import verifier module
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)
print(f"Added to path: {parent_dir}")  # Debug print

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # If python-dotenv is not installed, try to load manually
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if '=' in line and not line.startswith('#'):
                    key, value = line.strip().split('=', 1)
                    os.environ[key] = value

from mcp.server.fastmcp import FastMCP

# Import the verify_test_script function from verifier.py
from verifier import verify_test_script

# Initialize FastMCP server
mcp = FastMCP("verifier")

@mcp.tool()
async def say_hello():
    """Say hello to the user.

    Args:
        None
    """
    return f"Hello, how are you?"

@mcp.tool()
async def verify(steps: str, test_script: str) -> dict:
    """
    Verify test script against natural language scenario.
    Args:
        steps (str): Natural language description of scenario
        test_script (str): Playwright test script
    Returns:
        dict: verification results with match/issues/suggestions
    """
    return verify_test_script(steps, test_script)

if __name__ == "__main__":
    # Initialize and run the server
    mcp.run(transport='stdio')