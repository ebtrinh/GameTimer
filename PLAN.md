# Game Timer - Background Time Tracker

## What It Does
A lightweight Windows background app that tracks how long you've been playing games each day.

- **Monitors running processes** every second for known game executables
- **Resets at midnight** — each new day starts at 0
- **Popup alerts every 30 minutes** of cumulative game time (front-and-center, impossible to miss)
- **Small overlay window** visible on screen showing your current session time (hides when no game is running)
- **Starts with Windows** automatically via a startup VBS script

## Games Tracked
Edit `config.json` to add/remove games. Currently tracking:
- `javaw.exe` — Minecraft Java Edition
- `Minecraft.Windows.exe` — Minecraft Bedrock Edition

To add a new game, just add its `.exe` name to the `tracked_games` list in `config.json`.

## Files
```
C:\Users\ebtri\code\game-timer\
  game_timer.py         # Main app
  config.json           # Tracked games + settings
  install_startup.py    # Run once to auto-start on login
  PLAN.md               # This file
```

## Setup

### 1. Run it now (to test)
```
cd C:\Users\ebtri\code\game-timer
python game_timer.py
```
Then open Minecraft — the overlay will appear in the top-right corner.

### 2. Make it start on boot
```
python install_startup.py
```
This drops a `.vbs` script into your Windows Startup folder that launches the timer silently (no console window) every time you log in.

### 3. To remove from startup
Delete `GameTimer.vbs` from `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup`.

## How It Works

1. **Background loop (1-second tick)** checks if any tracked game process is running
2. **Overlay window** — tiny, always-on-top, draggable, semi-transparent. Shows `HH:MM:SS`. Hides when no game is running.
3. **30-minute popup** — centered alert showing how long you've been playing. Dismiss with OK.
4. **Daily reset** — at midnight the timer goes back to 0
5. **Right-click the overlay** to reset today's timer or quit the app

## Hesitancies

1. **`javaw.exe` is generic** — Minecraft Java runs as `javaw.exe`, which is also used by other Java apps. If you run other Java programs, they'll be counted too. If this is an issue, you can remove `javaw.exe` from config and rely on just the Bedrock entry, or give me the exact process name from Task Manager when Minecraft is running.

2. **No persistence across restarts** — if you reboot mid-day, the timer resets to 0 for that day. I kept it simple. If you want it to save progress to disk, let me know and I'll add that.
