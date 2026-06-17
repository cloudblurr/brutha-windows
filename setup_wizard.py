#!/usr/bin/env python3
"""
BRUTHA Windows Setup Wizard
Easy one-click setup for first-time users
"""

import os
import sys
import subprocess
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

APP_DIR = Path(os.getenv('APPDATA')) / "BRUTHA"

def install_dependencies():
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def create_directories():
    (APP_DIR / "skills").mkdir(parents=True, exist_ok=True)
    (APP_DIR / "profiles").mkdir(parents=True, exist_ok=True)
    (APP_DIR / "logs").mkdir(exist_ok=True)

def add_to_startup():
    import winreg
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_path = f'"{sys.executable}" "{Path(__file__).parent / "brutha.py"}"'
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, "BRUTHA", 0, winreg.REG_SZ, app_path)
        winreg.CloseKey(key)
    except Exception as e:
        print(f"Startup registration note: {e}")

def run_wizard():
    root = tk.Tk()
    root.title("BRUTHA Setup Wizard")
    root.geometry("500x350")

    def start_install():
        try:
            install_dependencies()
            create_directories()
            add_to_startup()
            messagebox.showinfo("Success", "BRUTHA has been installed and added to startup!")
            root.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    ttk.Label(root, text="Welcome to BRUTHA for Windows", font=("Arial", 16)).pack(pady=20)
    ttk.Label(root, text="This wizard will install dependencies and configure Windows integration.").pack(pady=10)

    ttk.Button(root, text="Install & Configure", command=start_install).pack(pady=30)
    ttk.Button(root, text="Exit", command=root.destroy).pack()

    root.mainloop()

if __name__ == "__main__":
    run_wizard()