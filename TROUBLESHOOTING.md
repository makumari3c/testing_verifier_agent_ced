# MCP Playwright Test Verifier - Troubleshooting Guide

## 🚨 Quick Problem Solver

### Problem: Tool not showing in MCP list
**Symptoms**: `playwright-test-verifier` doesn't appear in available MCP tools

**Solutions**:
```bash
# 1. Check if virtual environment Python is used in config
cat ~/.cursor/mcp.json | grep python
# Should show: /path/to/your/project/venv/bin/python3

# 2. Validate configuration syntax
python3 -m json.tool ~/.cursor/mcp.json

# 3. Test MCP server startup
cd /path/to/your/project
source venv/bin/activate
timeout 3s python3 mcp_tool_verifier.py

# 4. Restart IDE completely
```

---

### Problem: "Module not found: mcp"
**Symptoms**: `ModuleNotFoundError: No module named 'mcp'`

**Root Cause**: MCP config using system Python instead of virtual environment

**Solutions**:
```bash
# 1. Verify virtual environment exists
ls venv/bin/python3  # Should exist

# 2. Update MCP configuration to use venv Python
# Edit ~/.cursor/mcp.json:
{
  "mcpServers": {
    "playwright-test-verifier": {
      "command": "/FULL/PATH/TO/PROJECT/venv/bin/python3",  # ← This is key!
      "args": ["/FULL/PATH/TO/PROJECT/mcp_tool_verifier.py"]
    }
  }
}

# 3. Or run automatic setup
python3 setup_mcp.py
```

---

### Problem: "Module not found: langchain_groq"
**Symptoms**: Dependencies not found even with correct Python

**Solutions**:
```bash
# 1. Activate virtual environment
source venv/bin/activate

# 2. Install/reinstall dependencies
pip install -r requirement.txt

# 3. Verify installation
pip list | grep -E "(mcp|langchain|groq)"

# 4. Test imports manually
python3 -c "from langchain_groq import ChatGroq; print('OK')"
```

---

### Problem: "Invalid Groq API key"
**Symptoms**: Authentication errors when using verify() function

**Solutions**:
```bash
# 1. Verify API key format (starts with gsk_)
echo $GROQ_API_KEY

# 2. Test API key directly
curl -H "Authorization: Bearer $GROQ_API_KEY" \
     -H "Content-Type: application/json" \
     https://api.groq.com/openai/v1/models

# 3. Update MCP configuration with correct key
# Edit ~/.cursor/mcp.json env section
```

---

### Problem: Permission denied errors
**Symptoms**: Cannot execute script or access files

**Solutions**:
```bash
# 1. Make script executable
chmod +x mcp_tool_verifier.py setup_mcp.py

# 2. Check file ownership
ls -la mcp_tool_verifier.py

# 3. Fix permissions if needed
chown $USER:$USER mcp_tool_verifier.py
```

---

### Problem: Wrong file paths (cross-platform)
**Symptoms**: Hardcoded paths that don't work on your system

**Solutions**:
```bash
# 1. Use automatic setup (recommended)
python3 setup_mcp.py

# 2. Manual path detection
pwd  # Get current directory
source venv/bin/activate && which python3  # Get venv Python path

# 3. Update MCP config with YOUR paths
# Linux/Mac: /home/username/project/venv/bin/python3
# Windows: C:\Users\username\project\venv\Scripts\python.exe
```

---

## 🔍 Diagnostic Commands

### Full System Check
```bash
#!/bin/bash
echo "=== MCP Tool Diagnostic ==="
echo "Current directory: $(pwd)"
echo "Python executable: $(which python3)"
echo "Virtual env exists: $(ls venv/ 2>/dev/null && echo "YES" || echo "NO")"
echo "Virtual env Python: $(ls venv/bin/python3 2>/dev/null && echo "YES" || echo "NO")"
echo "MCP config file: $(ls ~/.cursor/mcp.json 2>/dev/null && echo "EXISTS" || echo "MISSING")"

# Test dependencies
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "MCP module: $(python3 -c 'import mcp; print("OK")' 2>/dev/null || echo "MISSING")"
    echo "LangChain: $(python3 -c 'import langchain_groq; print("OK")' 2>/dev/null || echo "MISSING")"
    echo "Verifier: $(python3 -c 'from verifier import verify_test_script; print("OK")' 2>/dev/null || echo "MISSING")"
fi

echo "==========================="
```

### Test MCP Server
```bash
# Start server with timeout (should not error)
cd /path/to/project
source venv/bin/activate
timeout 5s python3 mcp_tool_verifier.py
echo "Exit code: $?"  # Should be 124 (timeout) or 0
```

### Validate JSON Configuration
```bash
# Check JSON syntax
python3 -m json.tool ~/.cursor/mcp.json > /dev/null && echo "✅ Valid JSON" || echo "❌ Invalid JSON"

# Show current config
cat ~/.cursor/mcp.json | grep -A 10 "playwright-test-verifier"
```

---

## 🛠️ System-Specific Issues

### Linux/Ubuntu
```bash
# Common issues:
sudo apt update
sudo apt install python3-venv python3-pip

# If pip issues:
python3 -m pip install --upgrade pip
```

### macOS
```bash
# If Python issues:
brew install python3

# If permission issues:
sudo chown -R $(whoami) ~/.cursor/
```

### Windows
```powershell
# Use PowerShell or Git Bash
# Virtual environment activation:
venv\Scripts\activate

# Path format in MCP config:
"command": "C:\\Users\\YourName\\project\\venv\\Scripts\\python.exe"
```

---

## 📊 Log Analysis

### Enable Debug Logging
Add to your MCP configuration:
```json
{
  "mcpServers": {
    "playwright-test-verifier": {
      "command": "/path/to/venv/bin/python3",
      "args": ["/path/to/mcp_tool_verifier.py"],
      "env": {
        "GROQ_API_KEY": "your_key",
        "DEBUG": "1"
      }
    }
  }
}
```

### Check IDE Logs
- **Cursor**: Check developer tools console
- **Claude Desktop**: Look for error messages in the application

---

## 🆘 When All Else Fails

### Complete Fresh Setup
```bash
# 1. Remove virtual environment
rm -rf venv/

# 2. Remove MCP configuration
rm ~/.cursor/mcp.json

# 3. Start fresh
python3 -m venv venv
source venv/bin/activate
pip install -r requirement.txt
python3 setup_mcp.py

# 4. Restart IDE completely
```

### Manual Configuration Template
Create `~/.cursor/mcp.json`:
```json
{
  "mcpServers": {
    "playwright-test-verifier": {
      "command": "REPLACE_WITH_YOUR_VENV_PYTHON_PATH",
      "args": ["REPLACE_WITH_YOUR_SCRIPT_PATH"],
      "env": {
        "GROQ_API_KEY": "REPLACE_WITH_YOUR_API_KEY"
      }
    }
  }
}
```

### Get Help Paths
```bash
# Your virtual environment Python:
source venv/bin/activate && which python3

# Your script path:
pwd && ls mcp_tool_verifier.py

# Your home directory:
echo $HOME
```

---

## ✅ Success Checklist

Before asking for help, verify:

- [ ] Virtual environment created and activated
- [ ] Dependencies installed: `pip list | grep mcp`
- [ ] Script exists and is executable: `ls -la mcp_tool_verifier.py`
- [ ] MCP config uses virtual environment Python path
- [ ] Valid Groq API key in configuration
- [ ] JSON syntax is valid: `python3 -m json.tool ~/.cursor/mcp.json`
- [ ] IDE restarted after configuration changes
- [ ] No error messages when starting MCP server

---

## 📞 Getting Support

If you're still having issues:

1. **Run the diagnostic script** above and share the output
2. **Include your configuration**: `cat ~/.cursor/mcp.json`
3. **Share error messages** from IDE logs or terminal
4. **Specify your system**: OS, IDE version, Python version
5. **Describe what you've already tried**

This information will help identify the specific issue quickly!
