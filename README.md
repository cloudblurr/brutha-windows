# BRUTHA for Windows

Native Windows version of the BRUTHA / Hermes Agent with deep OS integration.

## Features
- System tray icon with quick actions
- Native Windows toast notifications
- PowerShell & Windows Terminal integration
- Auto-start with Windows
- **Setup Wizard** (one-click installation)
- **GUI Settings Panel**
- **Windows Service mode** (run as background service)
- Full skill system compatibility
- Seamless mesh with Windows OS

## Quick Start (Recommended)

```powershell
# 1. Clone or download this repo
cd brutha-windows

# 2. Run the Setup Wizard
python setup_wizard.py
```

The wizard will:
- Install all dependencies
- Create required folders
- Add BRUTHA to Windows startup

## Manual Installation

```powershell
pip install -r requirements.txt
python brutha.py
```

## Advanced Options

### GUI Settings
```powershell
python gui_settings.py
```

### Run as Windows Service
```powershell
python brutha_service.py install
python brutha_service.py start
```

### Skills
Place `.py` or `.md` skills in `%APPDATA%\BRUTHA\skills\`

## Integration with Linux Hermes
This Windows version is designed to work alongside the Linux Hermes Agent (profile `brutha`).

## Repository
https://github.com/YOUR_USERNAME/brutha-windows (update after push)