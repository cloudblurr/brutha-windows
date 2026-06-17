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

## Real-time xAI Cost Monitoring
BRUTHA now includes built-in tracking for xAI/Grok API usage to help you stay within budget.

- **Automatic logging** of every API call (model, tokens, cost)
- **Live dashboard** in Settings → "Billing & Usage" tab
- **Daily & monthly limits** with visual progress bars (default: $5/day, $50/month)
- **Budget alerts** on startup and via tray menu
- **Tray integration**: Right-click tray → "View Usage & Billing" or "Check Budget Alerts"
- **Local only** (no extra API calls) — costs calculated instantly using current xAI pricing

Usage is stored in `~/.brutha/xai_usage.json`. To integrate with your agent code:

```python
from xai_cost_tracker import log_usage, get_current_stats

# After every Grok API call:
log_usage("grok-4.3", input_tokens=1200, output_tokens=340)

stats = get_current_stats()
print(f"Today's spend: ${stats['today']['cost']:.4f}")
```

## Repository
https://github.com/cloudblurr/brutha-windows