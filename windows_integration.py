"""
Windows OS Integration Helpers for BRUTHA
- Auto-start on login
- PowerShell command execution
- Scheduled tasks
"""

import os
import subprocess
from pathlib import Path
import winreg

def add_to_startup():
    """Add BRUTHA to Windows startup"""
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_path = sys.executable + ' "' + str(Path(__file__).parent / "brutha.py") + '"'
    
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, "BRUTHA", 0, winreg.REG_SZ, app_path)
        winreg.CloseKey(key)
        print("BRUTHA added to Windows startup")
    except Exception as e:
        print(f"Failed to add to startup: {e}")

def run_powershell(command: str):
    """Execute PowerShell command with proper encoding"""
    result = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command],
        capture_output=True,
        text=True,
        encoding='utf-8'
    )
    return result.stdout, result.stderr

if __name__ == "__main__":
    import sys
    add_to_startup()