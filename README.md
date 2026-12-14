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

## One-click macOS build from Windows

1. Install [GitHub CLI](https://cli.github.com/) on your Windows PC.
2. Double-click `BUILD_MAC_FROM_WINDOWS.bat`.
3. On first use, sign in to GitHub in the browser window when prompted.
4. The script starts a macOS-only GitHub Actions run, waits for both architectures, and downloads the two app archives into `builds\\macOS-<run-id>\\`.
5. Copy the `x86_64` ZIP to an Intel Mac, or the `arm64` ZIP to an Apple Silicon Mac. Extract the ZIP on the Mac and move `CuteTimer.app` into Applications.

You only need to install/sign into GitHub CLI once. After that, building both Mac versions is a double-click operation. No macOS machine or API token stored in the project is required.

## macOS quick start
1. Download and extract the repository on the Mac.
2. Install Python 3.10 or newer from https://www.python.org/downloads/macos/.
3. In Finder, right-click START_CUTE_TIMER.command and choose Open. On first launch it creates a local virtual environment, installs PySide6, and starts Cute Timer.
4. You can also run it from Terminal with ./START_CUTE_TIMER.command.

The Mac launcher uses macOS python3 and does not use the Windows BAT files. Preferences and daily stats are saved in ~/Library/Application Support/CuteTimer.

## Build macOS apps
On a Mac, double-click build_macos.command (or run it from Terminal). The app bundle is created at dist/CuteTimer.app. Keep the whole .app bundle together when moving it. GitHub Actions also builds separate Intel (x86_64) and Apple Silicon (arm64) app archives; download the matching artifact from the Actions run.

The automated app bundles are not signed or notarized with an Apple Developer ID. macOS may show a Gatekeeper warning the first time. For personal use, use Finder's right-click > Open flow after verifying that you downloaded the expected project build. Public distribution should add Developer ID signing and notarization.

## Discord streaming window

Use the **♡ Discord window** button in the main app to open a normal, resizable desktop window titled **For Hannouna Lbennounaa**. In Discord, start a Go Live screen share and select that exact window from the application list. The share window follows the main timer, phase, progress, and study task automatically. Close it with its title-bar X or use the same button to hide it.

On macOS, allow Discord under **System Settings > Privacy & Security > Screen & System Audio Recording**, then fully quit and reopen Discord before sharing if macOS asks you to refresh its permissions.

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
- START_CUTE_TIMER.bat / START_CUTE_TIMER.command: Windows / macOS launchers.
- BUILD_MAC_FROM_WINDOWS.bat: one-click remote macOS builds from Windows using GitHub CLI.
- run_dev.bat: Windows developer launcher.
- build_windows.bat / build_macos.command: Windows / macOS packaging helpers.

## Development
Create a virtual environment, install requirements-dev.txt, then run:

    python -m compileall -q app tests
    python -m pytest -q

GitHub Actions runs the timer tests on Windows and macOS, builds a Windows package, and produces separate Intel and Apple Silicon macOS app archives. Manual Windows-triggered builds can select macOS-only packaging.

## Notes
- Reset restarts the current phase and preserves the completed-session count.
- Skipping a focus session does not count it as completed.
- Changing durations resets and pauses the current phase.
- Daily totals are stored locally and roll over by local calendar date.

## Requirements
- Windows 10 or 11, or a macOS version supported by the installed PySide6 / Qt runtime.
- Python 3.10+ for source use.
- PySide6 6.8+.
- Internet access only for first-time dependency installation.