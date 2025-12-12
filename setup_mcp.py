#!/usr/bin/env python3
"""
MCP Playwright Test Verifier - Automatic Setup Script
=====================================================

This script automatically configures the MCP tool for your system by:
1. Detecting the correct Python paths
2. Finding the appropriate MCP configuration file
3. Creating or updating the MCP configuration
4. Validating the setup

Usage:
    python3 setup_mcp.py
    python3 setup_mcp.py --groq-key YOUR_API_KEY
"""

import os
import sys
import json
import platform
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any


def get_system_info():
    """Get system information for cross-platform compatibility."""
    return {
        'os': platform.system().lower(),
        'python_executable': sys.executable,
        'current_dir': Path.cwd(),
        'home_dir': Path.home()
    }


def find_virtual_env_python() -> Optional[Path]:
    """Find the virtual environment Python executable."""
    current_dir = Path.cwd()
    
    # Check common virtual environment locations
    venv_paths = [
        current_dir / 'venv',
        current_dir / '.venv',
        current_dir / 'env',
    ]
    
    for venv_path in venv_paths:
        if venv_path.exists():
            if platform.system().lower() == 'windows':
                python_exe = venv_path / 'Scripts' / 'python.exe'
            else:
                python_exe = venv_path / 'bin' / 'python3'
            
            if python_exe.exists():
                return python_exe.absolute()
    
    return None


def find_mcp_config_file() -> Optional[Path]:
    """Find the MCP configuration file for different applications."""
    home = Path.home()
    
    # Common MCP configuration locations
    config_locations = [
        home / '.cursor' / 'mcp.json',  # Cursor IDE
        home / 'Library' / 'Application Support' / 'Claude' / 'claude_desktop_config.json',  # Mac Claude
        home / 'AppData' / 'Roaming' / 'Claude' / 'claude_desktop_config.json',  # Windows Claude
        home / '.config' / 'claude' / 'claude_desktop_config.json',  # Linux Claude
    ]
    
    for config_path in config_locations:
        if config_path.parent.exists():
            return config_path
    
    # If no existing config directory found, default to Cursor
    cursor_config = home / '.cursor' / 'mcp.json'
    cursor_config.parent.mkdir(parents=True, exist_ok=True)
    return cursor_config


def get_groq_api_key() -> Optional[str]:
    """Get Groq API key from environment or user input."""
    # Try environment variable first
    api_key = os.getenv('GROQ_API_KEY')
    if api_key:
        return api_key
    
    # Try to read from existing config files
    existing_configs = [
        Path.cwd() / 'mcp_config.json',
        find_mcp_config_file()
    ]
    
    for config_file in existing_configs:
        if config_file and config_file.exists():
            try:
                with open(config_file) as f:
                    config = json.load(f)
                    servers = config.get('mcpServers', {})
                    for server_name, server_config in servers.items():
                        env_vars = server_config.get('env', {})
                        if 'GROQ_API_KEY' in env_vars:
                            return env_vars['GROQ_API_KEY']
            except Exception:
                continue
    
    return None


def create_mcp_configuration(python_path: Path, script_path: Path, api_key: str) -> Dict[str, Any]:
    """Create the MCP configuration dictionary."""
    return {
        "mcpServers": {
            "playwright-test-verifier": {
                "command": str(python_path),
                "args": [str(script_path)],
                "env": {
                    "GROQ_API_KEY": api_key
                }
            }
        }
    }


def update_mcp_config_file(config_file: Path, new_config: Dict[str, Any]) -> bool:
    """Update or create the MCP configuration file."""
    try:
        existing_config = {}
        
        # Load existing configuration if file exists
        if config_file.exists():
            with open(config_file) as f:
                existing_config = json.load(f)
        
        # Merge configurations
        if 'mcpServers' not in existing_config:
            existing_config['mcpServers'] = {}
        
        existing_config['mcpServers'].update(new_config['mcpServers'])
        
        # Write updated configuration
        with open(config_file, 'w') as f:
            json.dump(existing_config, f, indent=2)
        
        return True
    
    except Exception as e:
        print(f"❌ Error updating config file: {e}")
        return False


def validate_dependencies() -> bool:
    """Validate that required dependencies are available."""
    venv_python = find_virtual_env_python()
    if not venv_python:
        print("❌ Virtual environment not found!")
        return False
    
    try:
        # Test import of required modules
        result = subprocess.run([
            str(venv_python), '-c', 
            'import mcp.server.fastmcp; from verifier import verify_test_script; print("OK")'
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print("❌ Dependencies not properly installed:")
            print(result.stderr)
            return False
        
        print("✅ All dependencies are available")
        return True
        
    except Exception as e:
        print(f"❌ Error validating dependencies: {e}")
        return False


def main():
    """Main setup function."""
    print("🚀 MCP Playwright Test Verifier - Automatic Setup")
    print("=" * 50)
    
    # Get system information
    system_info = get_system_info()
    print(f"📋 System: {system_info['os'].title()}")
    print(f"📂 Current directory: {system_info['current_dir']}")
    
    # Find virtual environment Python
    venv_python = find_virtual_env_python()
    if not venv_python:
        print("❌ Virtual environment not found!")
        print("💡 Please create a virtual environment first:")
        print("   python3 -m venv venv")
        print("   source venv/bin/activate  # or venv\\Scripts\\activate on Windows")
        print("   pip install -r requirement.txt")
        sys.exit(1)
    
    print(f"🐍 Virtual environment Python: {venv_python}")
    
    # Find script path
    script_path = Path.cwd() / 'mcp_tool_verifier.py'
    if not script_path.exists():
        print(f"❌ Script not found: {script_path}")
        print("💡 Please run this setup from the verifier_mcp_tool directory")
        sys.exit(1)
    
    print(f"📜 Script path: {script_path}")
    
    # Get API key
    api_key = get_groq_api_key()
    if not api_key:
        print("🔑 Groq API key not found in environment or existing configs")
        api_key = input("Please enter your Groq API key: ").strip()
        if not api_key:
            print("❌ API key is required!")
            sys.exit(1)
    
    print("✅ Groq API key found")
    
    # Find MCP configuration file
    config_file = find_mcp_config_file()
    print(f"⚙️  MCP config file: {config_file}")
    
    # Validate dependencies
    if not validate_dependencies():
        print("💡 Please install dependencies:")
        print("   source venv/bin/activate")
        print("   pip install -r requirement.txt")
        sys.exit(1)
    
    # Create configuration
    mcp_config = create_mcp_configuration(venv_python, script_path, api_key)
    
    # Update configuration file
    if update_mcp_config_file(config_file, mcp_config):
        print("✅ MCP configuration updated successfully!")
        print(f"📁 Configuration file: {config_file}")
        print()
        print("🎉 Setup Complete!")
        print("=" * 20)
        print("Next steps:")
        print("1. Restart your IDE (Cursor/Claude Desktop)")
        print("2. Look for 'playwright-test-verifier' in your MCP tools")
        print("3. Test with: say_hello()")
        print("4. Use verify() function for test validation")
        print()
        print("📖 For troubleshooting, see SETUP_README.md")
        
        # Create a local config backup
        local_config_path = Path.cwd() / 'mcp_config_backup.json'
        with open(local_config_path, 'w') as f:
            json.dump(mcp_config, f, indent=2)
        print(f"💾 Backup configuration saved: {local_config_path}")
        
    else:
        print("❌ Failed to update MCP configuration")
        sys.exit(1)


if __name__ == "__main__":
    main()
