# GameTimer

A lightweight Windows overlay that tracks how long you've been playing games each day, with popup alerts at regular intervals.

## How to Add Games

1. Open `dist/config.json`
2. Add the game's `.exe` name to the `tracked_games` list:
   ```json
   {
       "tracked_games": [
           "javaw.exe",
           "Minecraft.Windows.exe",
           "RobloxPlayerBeta.exe",
           "ULTRAKILL.exe",
           "factorio.exe",
           "YourGame.exe"
       ],
       "popup_interval_minutes": 15
   }
   ```
3. Restart the app by going into the `dist` folder and running `GameTimer.exe`

To find the exact process name, open Task Manager while the game is running and look under the "Details" tab.

## Auto-Start on Startup

If you want GameTimer to start automatically when you log in, run:

```
python install_startup.py
```

To remove it from startup, delete `GameTimer.vbs` from `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup`.
