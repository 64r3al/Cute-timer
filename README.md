# Cute Timer

A pastel, kawaii-inspired Pomodoro study timer for Windows, with a separate draggable OBS overlay. The cat mascot and Qt artwork are original and are not affiliated with Sanrio or Hello Kitty.

## Features
- Accurate monotonic-clock focus and break countdowns.
- Configurable focus, short-break, long-break, and long-break interval.
- Start, pause, resume, reset, and skip controls.
- Independent auto-start settings for breaks and focus sessions.
- Classic, Deep Work, Long Focus, and custom presets.
- Daily focus-time, completed-session, and goal tracking.
- Separate borderless OBS overlay with glass, transparent, and chroma-green backgrounds.
- Light pink and midnight themes; locally saved settings and daily totals.

## Windows quick start
1. Install Python 3.10 or newer from https://www.python.org/downloads/ and enable the Python Launcher.
2. Download or clone this repository.
3. Double-click START_CUTE_TIMER.bat.
4. On first launch, the script creates a virtual environment, installs the UI runtime, and starts the app.

## Build a Windows app
Double-click build_windows.bat. The packaged application is created in dist/CuteTimer/. Keep the entire folder together when sharing it. START_CUTE_TIMER.bat detects and launches the packaged EXE when it exists.

## Discord streaming window

Use the **♡ Discord window** button in the main app to open a normal, resizable desktop window titled **For Hannouna Lbennounaa**. In Discord, start a Go Live screen share and select that exact window from the application list. The share window follows the main timer, phase, progress, and study task automatically. Close it with its title-bar X or use the same button to hide it.

This is a separate window from the OBS overlay; both options remain available.

## OBS setup
1. Open the app and click Stream overlay.
2. In Preferences, choose Soft glass, Transparent, or Chroma green.
3. In OBS, add a Window Capture source and select Cute Timer · Stream Overlay.
4. Resize and position the overlay. Drag it to move it.

For the most reliable OBS keying, choose Chroma green and add an OBS Chroma Key filter. Native transparency depends on the Windows capture method and graphics setup.

## Shortcuts
- Space: start / pause / resume.
- Ctrl + R: reset the current phase.

## Project layout
- app/timer_engine.py: UI-independent timer state machine.
- app/storage.py: atomic local preferences and daily totals.
- app/ui/: dashboard, settings, custom widgets, and stream overlay.
- tests/: deterministic timer tests using a fake clock.
- START_CUTE_TIMER.bat: end-user launcher.
- run_dev.bat: developer launcher.
- build_windows.bat: PyInstaller packaging helper.

## Development
Create a virtual environment, install requirements-dev.txt, then run:

    python -m compileall -q app tests
    python -m pytest -q

GitHub Actions runs the timer tests on Windows and builds a downloadable Windows artifact on pushes and pull requests targeting main.

## Notes
- Reset restarts the current phase and preserves the completed-session count.
- Skipping a focus session does not count it as completed.
- Changing durations resets and pauses the current phase.
- Daily totals are stored locally and roll over by local calendar date.

## Requirements
- Windows 10 or 11.
- Python 3.10+ for source use.
- PySide6 6.8+.
- Internet access only for first-time dependency installation.