import tkinter as tk
from tkinter import ttk, messagebox
import json
from pathlib import Path

CONFIG_FILE = Path.home() / ".brutha" / "config.json"

def load_config():
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {"autostart": True, "notifications": True, "profile": "brutha"}

def save_config(config):
    CONFIG_FILE.parent.mkdir(exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(config, indent=2))

def open_settings():
    root = tk.Tk()
    root.title("BRUTHA Settings")
    root.geometry("400x300")

    config = load_config()

    autostart_var = tk.BooleanVar(value=config.get("autostart", True))
    notify_var = tk.BooleanVar(value=config.get("notifications", True))

    ttk.Checkbutton(root, text="Start with Windows", variable=autostart_var).pack(pady=10)
    ttk.Checkbutton(root, text="Enable Notifications", variable=notify_var).pack(pady=10)

    def save():
        new_config = {
            "autostart": autostart_var.get(),
            "notifications": notify_var.get(),
            "profile": "brutha"
        }
        save_config(new_config)
        messagebox.showinfo("Saved", "Settings saved successfully")
        root.destroy()

    ttk.Button(root, text="Save", command=save).pack(pady=20)
    root.mainloop()