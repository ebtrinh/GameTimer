import psutil
import tkinter as tk
import json
import os
import sys
import time
import threading
from datetime import date

if getattr(sys, "frozen", False):
    SCRIPT_DIR = os.path.dirname(sys.executable)
else:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "config.json")
DATA_PATH = os.path.join(SCRIPT_DIR, "data.json")

# Colors
BG = "#1a1a2e"
BG_LIGHT = "#16213e"
ACCENT = "#e94560"
TEXT = "#eaeaea"
TEXT_DIM = "#8899aa"


def load_config():
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)


def load_data():
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r") as f:
            return json.load(f)
    return {}


def save_data(today_str, total_seconds, history=None):
    obj = {"date": today_str, "total_seconds": total_seconds}
    if history is not None:
        obj["history"] = history
    with open(DATA_PATH, "w") as f:
        json.dump(obj, f)


def is_game_running(game_processes):
    for proc in psutil.process_iter(["name"]):
        try:
            name = proc.info["name"]
            if name and name.lower() in game_processes:
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False


def format_time(seconds):
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def format_time_spoken(seconds):
    h = seconds // 3600
    m = (seconds % 3600) // 60
    parts = []
    if h > 0:
        parts.append(f"{h}h")
    if m > 0:
        parts.append(f"{m}m")
    if not parts:
        parts.append("0m")
    return " ".join(parts)


class GameTimer:
    def __init__(self):
        self.config = load_config()
        self.game_processes = [p.lower() for p in self.config["tracked_games"]]
        self.popup_interval = self.config.get("popup_interval_minutes", 30) * 60

        self.today = date.today()
        self.total_seconds = 0
        self.last_popup_threshold = 0
        self.history = []

        # Restore from disk
        data = load_data()
        self.history = data.get("history", [])
        if data.get("date") == self.today.isoformat():
            self.total_seconds = data.get("total_seconds", 0)
            self.last_popup_threshold = (
                (self.total_seconds // self.popup_interval) * self.popup_interval
            )
        elif data.get("date") and data.get("total_seconds", 0) > 0:
            # Previous day's data not yet archived — save it to history
            self.history.append({
                "date": data["date"],
                "total_seconds": data["total_seconds"]
            })
        self.game_active = False
        self.running = True
        self.popup_open = False

        self._build_overlay()
        self._start_monitor()
        self._update_ui()
        self.root.mainloop()

    def _build_overlay(self):
        self.root = tk.Tk()
        self.root.title("Game Timer")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.88)
        self.root.configure(bg=BG)

        screen_w = self.root.winfo_screenwidth()
        self.root.geometry(f"180x90+{screen_w - 195}+15")

        # Header
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=8, pady=(6, 0))

        dot = tk.Label(header, text="\u25cf", fg=TEXT_DIM, bg=BG, font=("Segoe UI", 8))
        dot.pack(side="left")
        self.status_dot = dot

        title = tk.Label(
            header, text="GAME TIMER", fg=TEXT_DIM, bg=BG,
            font=("Segoe UI", 8, "bold")
        )
        title.pack(side="left", padx=(4, 0))

        # Average display
        self.avg_label = tk.Label(
            self.root, text=self._avg_text(), fg=TEXT_DIM, bg=BG,
            font=("Segoe UI", 7)
        )
        self.avg_label.pack(padx=8, pady=(2, 0))

        # Time display
        self.time_label = tk.Label(
            self.root, text="00:00:00", fg=TEXT, bg=BG,
            font=("Consolas", 22, "bold")
        )
        self.time_label.pack(padx=8, pady=(0, 6))

        # Dragging
        self._drag_data = {"x": 0, "y": 0}
        for widget in [self.root, header, dot, title, self.avg_label, self.time_label]:
            widget.bind("<Button-1>", self._drag_start)
            widget.bind("<B1-Motion>", self._drag_move)

        # Right-click menu
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="Set Popup Interval", command=self._show_interval_dialog)
        self.menu.add_command(label="Reset Today", command=self._reset_today)
        self.menu.add_separator()
        self.menu.add_command(label="Quit", command=self._quit)

        for widget in [self.root, header, dot, title, self.avg_label, self.time_label]:
            widget.bind("<Button-3>", self._show_menu)

        # Show immediately
        self.time_label.config(text=format_time(self.total_seconds))

    def _drag_start(self, event):
        self._drag_data["x"] = event.x_root - self.root.winfo_x()
        self._drag_data["y"] = event.y_root - self.root.winfo_y()

    def _drag_move(self, event):
        x = event.x_root - self._drag_data["x"]
        y = event.y_root - self._drag_data["y"]
        self.root.geometry(f"+{x}+{y}")

    def _show_menu(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)

    def _avg_text(self):
        if not self.history:
            return "AVG: no data yet"
        total = sum(d["total_seconds"] for d in self.history)
        avg_sec = total // len(self.history)
        return f"AVG: {format_time_spoken(avg_sec)}/day ({len(self.history)}d)"

    def _reset_today(self):
        self.total_seconds = 0
        self.last_popup_threshold = 0
        save_data(self.today.isoformat(), 0, self.history)

    def _start_monitor(self):
        thread = threading.Thread(target=self._monitor_loop, daemon=True)
        thread.start()

    def _reload_config(self):
        try:
            config = load_config()
            self.game_processes = [p.lower() for p in config["tracked_games"]]
            self.config = config
        except Exception:
            pass

    def _monitor_loop(self):
        reload_counter = 0
        while self.running:
            # Reload config every 30 seconds
            reload_counter += 1
            if reload_counter >= 30:
                reload_counter = 0
                self._reload_config()

            # Daily reset
            now = date.today()
            if now != self.today:
                # Archive yesterday's total
                if self.total_seconds > 0:
                    self.history.append({
                        "date": self.today.isoformat(),
                        "total_seconds": self.total_seconds
                    })
                self.today = now
                self.total_seconds = 0
                self.last_popup_threshold = 0
                save_data(self.today.isoformat(), 0, self.history)
                self.root.after(0, lambda: self.avg_label.config(text=self._avg_text()))

            if is_game_running(self.game_processes):
                self.game_active = True
                self.total_seconds += 1

                # Save every 10 seconds to avoid hammering disk
                if self.total_seconds % 10 == 0:
                    save_data(self.today.isoformat(), self.total_seconds, self.history)

                # Check popup threshold
                next_threshold = self.last_popup_threshold + self.popup_interval
                if self.total_seconds >= next_threshold:
                    self.last_popup_threshold = (
                        (self.total_seconds // self.popup_interval) * self.popup_interval
                    )
                    self.root.after(0, self._show_popup)
            else:
                self.game_active = False

            time.sleep(1)

    def _update_ui(self):
        if not self.running:
            return

        self.time_label.config(text=format_time(self.total_seconds))
        if self.game_active:
            self.status_dot.config(fg=ACCENT)
        else:
            self.status_dot.config(fg=TEXT_DIM)

        self.root.after(500, self._update_ui)

    def _show_popup(self):
        if self.popup_open:
            return
        self.popup_open = True

        interval_min = self.popup_interval // 60
        total_str = format_time_spoken(self.total_seconds)

        popup = tk.Toplevel(self.root)
        popup.title("Game Timer Alert")
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)
        popup.configure(bg=BG_LIGHT)

        w, h = 420, 200
        sw = popup.winfo_screenwidth()
        sh = popup.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        popup.geometry(f"{w}x{h}+{x}+{y}")

        # Red top bar
        tk.Frame(popup, bg=ACCENT, height=4).pack(fill="x")

        # Warning icon
        tk.Label(
            popup, text="\u23f0", fg=ACCENT, bg=BG_LIGHT,
            font=("Segoe UI", 28)
        ).pack(pady=(16, 4))

        # Message
        msg = f"You've been gaming for {interval_min} more minutes."
        tk.Label(
            popup, text=msg, fg=TEXT, bg=BG_LIGHT,
            font=("Segoe UI", 11)
        ).pack()

        total_msg = f"Total today: {total_str}"
        tk.Label(
            popup, text=total_msg, fg=ACCENT, bg=BG_LIGHT,
            font=("Segoe UI", 13, "bold")
        ).pack(pady=(2, 0))

        # OK button
        btn = tk.Button(
            popup, text="OK", fg=TEXT, bg=ACCENT,
            activebackground="#c73e54", activeforeground=TEXT,
            font=("Segoe UI", 10, "bold"), relief="flat",
            padx=30, pady=4,
            command=lambda: self._close_popup(popup)
        )
        btn.pack(pady=(12, 0))

        popup.protocol("WM_DELETE_WINDOW", lambda: self._close_popup(popup))
        popup.focus_force()

    def _close_popup(self, popup):
        self.popup_open = False
        popup.destroy()

    def _show_interval_dialog(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("Set Popup Interval")
        dlg.overrideredirect(True)
        dlg.attributes("-topmost", True)
        dlg.configure(bg=BG_LIGHT)

        w, h = 300, 140
        sw = dlg.winfo_screenwidth()
        sh = dlg.winfo_screenheight()
        dlg.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

        tk.Frame(dlg, bg=ACCENT, height=4).pack(fill="x")

        tk.Label(
            dlg, text="Popup interval (minutes):", fg=TEXT, bg=BG_LIGHT,
            font=("Segoe UI", 11)
        ).pack(pady=(16, 6))

        var = tk.StringVar(value=str(self.popup_interval // 60))
        entry = tk.Entry(
            dlg, textvariable=var, fg=TEXT, bg=BG, insertbackground=TEXT,
            font=("Consolas", 14), width=6, justify="center", relief="flat"
        )
        entry.pack()
        entry.select_range(0, tk.END)
        entry.focus_set()

        def apply():
            try:
                mins = int(var.get())
                if mins < 1:
                    mins = 1
            except ValueError:
                dlg.destroy()
                return
            self.popup_interval = mins * 60
            self.last_popup_threshold = (
                (self.total_seconds // self.popup_interval) * self.popup_interval
            )
            # Save to config
            self.config["popup_interval_minutes"] = mins
            with open(CONFIG_PATH, "w") as f:
                json.dump(self.config, f, indent=4)
            dlg.destroy()

        entry.bind("<Return>", lambda e: apply())

        btn_frame = tk.Frame(dlg, bg=BG_LIGHT)
        btn_frame.pack(pady=(10, 0))
        tk.Button(
            btn_frame, text="Save", fg=TEXT, bg=ACCENT,
            activebackground="#c73e54", activeforeground=TEXT,
            font=("Segoe UI", 10, "bold"), relief="flat", padx=20, pady=2,
            command=apply
        ).pack(side="left", padx=4)
        tk.Button(
            btn_frame, text="Cancel", fg=TEXT, bg=TEXT_DIM,
            activebackground="#6a7a8a", activeforeground=TEXT,
            font=("Segoe UI", 10), relief="flat", padx=14, pady=2,
            command=dlg.destroy
        ).pack(side="left", padx=4)

    def _quit(self):
        self.running = False
        save_data(self.today.isoformat(), self.total_seconds, self.history)
        self.root.destroy()


if __name__ == "__main__":
    GameTimer()
