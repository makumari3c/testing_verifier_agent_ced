# MCP Playwright Test Verifier - Setup Guide

## 🎯 What This Tool Does
This MCP (Model Context Protocol) tool verifies Playwright test scripts against natural language scenarios using Groq's LLM. It provides two main functions:
- `say_hello`: Test function to verify the tool is working
- `verify`: Compares test scenarios with Playwright code and identifies issues

## ⚠️ Common Setup Problems & Solutions

### The Main Issue: **Python Environment Mismatch**
**Problem**: MCP configurations often use system Python (`/usr/bin/python3`) while dependencies are installed in virtual environments, causing "Module not found" errors.

**Solution**: Always configure MCP to use the virtual environment's Python executable.

### Other Common Issues:
1. **Hardcoded paths** - Won't work across different systems/users
2. **Missing dependencies** - Requirements not properly installed 
3. **Incorrect MCP configuration** - Wrong paths or environment variables
4. **Permission issues** - Scripts not executable or accessible

## 🚀 Universal Setup Instructions

### Step 1: Clone/Navigate to Project
```bash
cd /path/to/your/project/ValidationAgent/verifier_mcp_tool
```

### Step 2: Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirement.txt
```

### Step 4: Get Your Groq API Key
1. Sign up at [console.groq.com](https://console.groq.com)
2. Create an API key
3. Keep it secure - you'll need it for configuration

### Step 5: Configure MCP (Automatic Setup)
Run the setup script (creates configuration automatically):
```bash
python3 setup_mcp.py
```

Or **manually configure** by editing your MCP configuration file:

#### For Cursor IDE: `~/.cursor/mcp.json`
#### For Claude Desktop: `~/AppData/Roaming/Claude/claude_desktop_config.json` (Windows) or `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac)

```json
{
  "mcpServers": {
    "playwright-test-verifier": {
      "command": "/FULL/PATH/TO/YOUR/PROJECT/venv/bin/python3",
      "args": ["/FULL/PATH/TO/YOUR/PROJECT/mcp_tool_verifier.py"],
      "env": {
        "GROQ_API_KEY": "your_groq_api_key_here"
      }
    }
  }
}
```

**⚠️ Important**: Replace `/FULL/PATH/TO/YOUR/PROJECT/` with your actual project path!

### Step 6: Test the Setup
```bash
# Test dependencies
source venv/bin/activate
python3 -c "import mcp.server.fastmcp; from verifier import verify_test_script; print('✅ All dependencies working!')"

# Test MCP server startup (should timeout after 3s - that's expected)
timeout 3s python3 mcp_tool_verifier.py || echo "✅ MCP server started successfully"
```

### Step 7: Restart Your IDE
- **Cursor**: Restart completely to reload MCP configuration
- **Claude Desktop**: Restart the application

## 🔧 Path Detection Methods

### Method 1: Automatic Path Detection
```bash
# Get your current directory
pwd

# Get your virtual environment Python path
source venv/bin/activate && which python3
```

### Method 2: Use the Setup Script (Recommended)
The `setup_mcp.py` script automatically detects paths and creates the configuration.

## 🛠️ Cross-Platform Compatibility

### Linux/Mac:
- Virtual environment: `venv/bin/python3`
- Activation: `source venv/bin/activate`

### Windows:
- Virtual environment: `venv\Scripts\python.exe`
- Activation: `venv\Scripts\activate`

## 📋 Verification Checklist

Before reporting issues, verify:

- [ ] Virtual environment is created: `ls venv/`
- [ ] Dependencies installed: `pip list | grep mcp`
- [ ] Correct Python path in MCP config
- [ ] Groq API key is valid and set
- [ ] File permissions are correct: `ls -la mcp_tool_verifier.py`
- [ ] IDE/Application restarted after configuration

## 🐛 Troubleshooting

### "Module not found: mcp"
**Cause**: MCP config using system Python instead of venv Python
**Fix**: Update MCP config to use `venv/bin/python3`

### "Module not found: langchain_groq"
**Cause**: Dependencies not installed in the right environment
**Fix**: `source venv/bin/activate && pip install -r requirement.txt`

### "Tool not appearing in MCP list"
**Causes**: 
1. Wrong Python path in configuration
2. Configuration file syntax errors
3. IDE not restarted

**Fixes**:
1. Use `venv/bin/python3` in MCP config
2. Validate JSON syntax
3. Restart IDE completely

### "Permission denied"
**Fix**: `chmod +x mcp_tool_verifier.py`

### "Invalid Groq API key"
**Fix**: Verify your API key at [console.groq.com](https://console.groq.com)

## 🔄 Updates & Maintenance

### Updating Dependencies:
```bash
source venv/bin/activate
pip install --upgrade -r requirement.txt
```

### Changing API Keys:
Update the `env.GROQ_API_KEY` in your MCP configuration file and restart your IDE.

## 📖 Usage Examples

Once set up correctly, you can use these MCP tools:

### Test Connection:
```
Use the MCP tool: say_hello()
Expected: Returns greeting with API key confirmation
```

### Verify Test Script:
```
Use the MCP tool: verify(
  steps="1. Login to site\n2. Check dashboard", 
  test_script="your playwright code here"
)
Expected: Returns verification results with issues/suggestions
```

## 🎉 Success Indicators

You'll know it's working when:
1. `playwright-test-verifier` appears in your MCP tools list
2. `say_hello()` returns a greeting with your API key
3. `verify()` function accepts test scenarios and scripts
4. No "Module not found" errors in logs

## 📞 Support

If you're still having issues:
1. Check the troubleshooting section above
2. Verify all paths are absolute and correct
3. Ensure virtual environment is activated during setup
4. Double-check your Groq API key validity

---
*This setup guide ensures the MCP Playwright Test Verifier works across different operating systems and development environments.*
