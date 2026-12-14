@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"
title Cute Timer - One-click macOS builder

set "REPO=64r3al/Cute-timer"
set "WORKFLOW=ci.yml"

echo ========================================================
echo       CUTE TIMER - ONE-CLICK macOS BUILD
echo ========================================================
echo.
echo This PC will ask GitHub's macOS runners to build:
echo   - Intel MacBook app (x86_64)
echo   - Apple Silicon Mac app (arm64)
echo.

where gh >nul 2>nul
if errorlevel 1 goto :no_gh

gh auth status -h github.com >nul 2>nul
if errorlevel 1 goto :login
goto :dispatch

:login
echo GitHub CLI is installed but not signed in.
echo A browser window will open for a one-time GitHub sign-in.
gh auth login --hostname github.com --git-protocol https --web --scopes repo,workflow
if errorlevel 1 goto :failed

:dispatch
echo.
echo Checking GitHub permissions for workflow dispatch...
gh auth refresh --hostname github.com --scopes repo,workflow
if errorlevel 1 goto :failed
echo.
echo Checking the latest previous macOS build request...
set "OLD_RUN_ID="
for /f "usebackq delims=" %%I in (`gh run list --repo %REPO% --workflow %WORKFLOW% --event workflow_dispatch --limit 1 --json databaseId --jq ".[0].databaseId // 0" 2^>nul`) do set "OLD_RUN_ID=%%I"
if not defined OLD_RUN_ID set "OLD_RUN_ID=0"

echo Requesting a macOS-only build from GitHub...
gh workflow run %WORKFLOW% --repo %REPO% --ref main -f target=macos
if errorlevel 1 goto :failed

echo.
echo Waiting for GitHub to create the build...
set "RUN_ID="
for /l %%N in (1,1,45) do (
  for /f "usebackq delims=" %%I in (`gh run list --repo %REPO% --workflow %WORKFLOW% --branch main --event workflow_dispatch --limit 1 --json databaseId --jq ".[0].databaseId // 0" 2^>nul`) do set "RUN_ID=%%I"
  if defined RUN_ID if not "!OLD_RUN_ID!"=="!RUN_ID!" goto :run_found
  timeout /t 2 /nobreak >nul
)
echo Could not find the new GitHub Actions run.
echo Open https://github.com/%REPO%/actions and check whether the workflow was started.
goto :failed

:run_found
echo Build run ID: %RUN_ID%
echo.
echo GitHub is building both Mac versions. This window will wait for completion.
gh run watch %RUN_ID% --repo %REPO% --exit-status
if errorlevel 1 goto :failed

set "OUTPUT_DIR=%~dp0builds\macOS-%RUN_ID%"
if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"
echo.
echo Downloading both Mac build artifacts...
gh run download %RUN_ID% --repo %REPO% --dir "%OUTPUT_DIR%" --name CuteTimer-macOS-x86_64 --name CuteTimer-macOS-arm64
if errorlevel 1 goto :failed

echo.
echo ========================================================
echo BUILD COMPLETE
echo ========================================================
echo Your Mac app archives are here:
echo %OUTPUT_DIR%
echo.
echo Files downloaded:
dir /s /b "%OUTPUT_DIR%\*.zip"
echo.
echo For an Intel MacBook, copy the x86_64 ZIP to the Mac.
echo For an Apple Silicon Mac, copy the arm64 ZIP to the Mac.
echo Unzip the archive on macOS, then move CuteTimer.app to Applications.
echo The app is not Apple-signed or notarized yet.
echo.
start "" explorer "%OUTPUT_DIR%"
pause
exit /b 0

:no_gh
echo GitHub CLI (gh) is required for this one-click builder.
echo Install it from https://cli.github.com/
echo Then run this BAT file again.
echo.
pause
exit /b 1

:failed
echo.
echo The Mac build did not complete or the artifacts could not be downloaded.
echo Check GitHub Actions: https://github.com/%REPO%/actions
echo.
pause
exit /b 1
