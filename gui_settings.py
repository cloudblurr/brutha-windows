import tkinter as tk
from tkinter import ttk, messagebox
import json
from pathlib import Path
import threading

from xai_cost_tracker import get_current_stats, set_budget, check_budget_alerts

CONFIG_FILE = Path.home() / ".brutha" / "config.json"

def load_config():
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {"autostart": True, "notifications": True, "profile": "brutha", "daily_budget": 5.0, "monthly_budget": 50.0}

def save_config(config):
    CONFIG_FILE.parent.mkdir(exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(config, indent=2))

def open_settings():
    root = tk.Tk()
    root.title("BRUTHA Settings")
    root.geometry("520x420")
    
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)
    
    # === General Tab ===
    general_frame = ttk.Frame(notebook)
    notebook.add(general_frame, text="General")
    
    config = load_config()
    
    autostart_var = tk.BooleanVar(value=config.get("autostart", True))
    notify_var = tk.BooleanVar(value=config.get("notifications", True))
    
    ttk.Checkbutton(general_frame, text="Start with Windows", variable=autostart_var).pack(pady=15, anchor="w", padx=20)
    ttk.Checkbutton(general_frame, text="Enable Notifications", variable=notify_var).pack(pady=5, anchor="w", padx=20)
    
    # === Billing & Usage Tab ===
    billing_frame = ttk.Frame(notebook)
    notebook.add(billing_frame, text="Billing & Usage")
    
    stats = get_current_stats()
    
    # Today's usage
    today_frame = ttk.LabelFrame(billing_frame, text="Today", padding=10)
    today_frame.pack(fill="x", padx=10, pady=5)
    
    ttk.Label(today_frame, text=f"Spend: ${stats['today']['cost']:.4f} / ${stats['today']['limit_usd']:.2f}").pack(anchor="w")
    ttk.Label(today_frame, text=f"Requests: {stats['today']['requests']}  |  Tokens: {stats['today']['tokens']:,}").pack(anchor="w")
    progress_today = ttk.Progressbar(today_frame, maximum=100, value=stats['today']['percent'], length=300)
    progress_today.pack(pady=3, anchor="w")
    ttk.Label(today_frame, text=f"{stats['today']['percent']}% of daily limit").pack(anchor="w")
    
    # Monthly usage
    month_frame = ttk.LabelFrame(billing_frame, text="This Month", padding=10)
    month_frame.pack(fill="x", padx=10, pady=5)
    
    ttk.Label(month_frame, text=f"Spend: ${stats['this_month']['cost']:.4f} / ${stats['this_month']['limit_usd']:.2f}").pack(anchor="w")
    ttk.Label(month_frame, text=f"Requests: {stats['this_month']['requests']}  |  Tokens: {stats['this_month']['tokens']:,}").pack(anchor="w")
    progress_month = ttk.Progressbar(month_frame, maximum=100, value=stats['this_month']['percent'], length=300)
    progress_month.pack(pady=3, anchor="w")
    ttk.Label(month_frame, text=f"{stats['this_month']['percent']}% of monthly limit").pack(anchor="w")
    
    # Budget settings
    budget_frame = ttk.LabelFrame(billing_frame, text="Budget Limits", padding=10)
    budget_frame.pack(fill="x", padx=10, pady=10)
    
    daily_var = tk.DoubleVar(value=stats['budget']['daily_limit_usd'])
    monthly_var = tk.DoubleVar(value=stats['budget']['monthly_limit_usd'])
    
    ttk.Label(budget_frame, text="Daily limit (USD):").grid(row=0, column=0, sticky="w", padx=5)
    ttk.Entry(budget_frame, textvariable=daily_var, width=8).grid(row=0, column=1, padx=5)
    
    ttk.Label(budget_frame, text="Monthly limit (USD):").grid(row=1, column=0, sticky="w", padx=5)
    ttk.Entry(budget_frame, textvariable=monthly_var, width=8).grid(row=1, column=1, padx=5)
    
    def save_budgets():
        set_budget(daily_limit=daily_var.get(), monthly_limit=monthly_var.get())
        messagebox.showinfo("Saved", "Budget limits updated")
        root.destroy()
        open_settings()  # Refresh
    
    ttk.Button(budget_frame, text="Save Budgets", command=save_budgets).grid(row=2, column=0, columnspan=2, pady=8)
    
    # Recent activity
    recent_frame = ttk.LabelFrame(billing_frame, text="Recent Requests (last 5)", padding=5)
    recent_frame.pack(fill="both", expand=True, padx=10, pady=5)
    
    text = tk.Text(recent_frame, height=6, font=("Consolas", 8))
    text.pack(fill="both")
    for req in stats['recent_requests'][:5]:
        line = f"{req['timestamp'][:19]} | {req['model'][:12]:12} | ${req['cost_usd']:.4f} | {req['input_tokens']}+{req['output_tokens']} tok\n"
        text.insert("end", line)
    text.config(state="disabled")
    
    # Alert status
    alert = check_budget_alerts()
    if alert:
        ttk.Label(billing_frame, text=f"⚠ {alert}", foreground="red").pack(pady=5)
    
    # === Save button for General tab ===
    def save():
        new_config = {
            "autostart": autostart_var.get(),
            "notifications": notify_var.get(),
            "profile": "brutha",
            "daily_budget": daily_var.get(),
            "monthly_budget": monthly_var.get()
        }
        save_config(new_config)
        messagebox.showinfo("Saved", "Settings saved successfully")
        root.destroy()
    
    ttk.Button(root, text="Save All Settings", command=save).pack(pady=10)
    
    root.mainloop()