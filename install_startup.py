"""
Run this once to add Game Timer to Windows startup.
It creates a .vbs script in your Startup folder that launches
GameTimer.exe silently at login.
"""
import os
import sys

# When running as .exe, sys.executable is the .exe path
# When running as .py, use __file__ to find the directory
if getattr(sys, "frozen", False):
    script_dir = os.path.dirname(sys.executable)
else:
    script_dir = os.path.dirname(os.path.abspath(__file__))

# Prefer the .exe if it exists, fall back to .py
game_timer_exe = os.path.join(script_dir, "GameTimer.exe")
game_timer_py = os.path.join(script_dir, "game_timer.py")

startup_folder = os.path.join(
    os.environ["APPDATA"],
    "Microsoft", "Windows", "Start Menu", "Programs", "Startup"
)

vbs_path = os.path.join(startup_folder, "GameTimer.vbs")

if os.path.exists(game_timer_exe):
    vbs_content = f'''Set WshShell = CreateObject("WScript.Shell")
WshShell.Run """{game_timer_exe}""", 0, False
'''
else:
    vbs_content = f'''Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "pythonw ""{game_timer_py}""", 0, False
'''

with open(vbs_path, "w") as f:
    f.write(vbs_content)

print(f"Startup script created at:\n  {vbs_path}")
if os.path.exists(game_timer_exe):
    print(f"Will launch: {game_timer_exe}")
else:
    print(f"Will launch: {game_timer_py}")
print("Game Timer will now launch automatically when you log in.")
print("To remove, delete that file or run:")
print(f'  del "{vbs_path}"')
input("\nPress Enter to close...")
