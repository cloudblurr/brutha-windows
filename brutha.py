#!/usr/bin/env python3
"""
BRUTHA for Windows - Native Windows Hermes/BRUTHA Agent
Deep integration with Windows OS (tray, notifications, PowerShell)
Includes real-time xAI cost tracking.
"""

import os
import sys
import threading
from pathlib import Path

try:
    import pystray
    from PIL import Image
    from winotify import Notification, audio
except ImportError:
    print("Please install requirements: pip install -r requirements.txt")
    sys.exit(1)

from xai_cost_tracker import get_current_stats, check_budget_alerts

# Windows-specific paths
APP_DIR = Path(os.getenv('APPDATA')) / "BRUTHA"
SKILLS_DIR = APP_DIR / "skills"
PROFILES_DIR = APP_DIR / "profiles"
APP_DIR.mkdir(parents=True, exist_ok=True)
SKILLS_DIR.mkdir(exist_ok=True)
PROFILES_DIR.mkdir(exist_ok=True)

def send_windows_notification(title: str, message: str):
    """Native Windows toast notification"""
    toast = Notification(
        app_id="BRUTHA Agent",
        title=title,
        msg=message,
        duration="short"
    )
    toast.set_audio(audio.Default, loop=False)
    toast.show()

def create_tray_icon():
    """Create system tray icon with menu"""
    icon_image = Image.new('RGB', (64, 64), color=(30, 60, 114))
    
    def on_quit(icon, item):
        icon.stop()
        send_windows_notification("BRUTHA", "Agent stopped")
        sys.exit(0)
    
    def on_status(icon, item):
        stats = get_current_stats()
        msg = f"Today: ${stats['today']['cost']:.4f}\nMonth: ${stats['this_month']['cost']:.4f}\nRequests: {stats['total_requests']}"
        send_windows_notification("BRUTHA Status", msg)
    
    def on_usage(icon, item):
        # Open the full settings GUI which now includes billing
        try:
            from gui_settings import open_settings
            threading.Thread(target=open_settings, daemon=True).start()
        except Exception as e:
            send_windows_notification("Usage", f"Error opening usage: {e}")
    
    def on_alert_check(icon, item):
        alert = check_budget_alerts()
        if alert:
            send_windows_notification("Budget Alert", alert)
        else:
            send_windows_notification("Budget", "No alerts - spending within limits")
    
    menu = pystray.Menu(
        pystray.MenuItem("Status & Spend", on_status),
        pystray.MenuItem("View Usage & Billing", on_usage),
        pystray.MenuItem("Check Budget Alerts", on_alert_check),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Open Skills Folder", lambda icon, item: os.startfile(SKILLS_DIR)),
        pystray.MenuItem("Open Profiles Folder", lambda icon, item: os.startfile(PROFILES_DIR)),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit", on_quit)
    )
    
    icon = pystray.Icon("BRUTHA", icon_image, "BRUTHA Agent (brutha)", menu)
    return icon

def main():
    print("BRUTHA for Windows starting...")
    
    # Check for budget alerts on startup
    alert = check_budget_alerts()
    if alert:
        send_windows_notification("xAI Budget Warning", alert)
    
    send_windows_notification("BRUTHA", "Windows Agent started successfully")
    
    # Start tray in main thread
    icon = create_tray_icon()
    icon.run()

if __name__ == "__main__":
    main()