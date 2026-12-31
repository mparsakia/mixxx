@echo off
setlocal
title Mixxx Paper
if not exist "%~dp0app\mixxx.exe" (
    echo Please unzip the whole folder first, then start this file again.
    echo.
    pause
    exit /b 1
)
rem Own settings, so that an installed Mixxx keeps its library and preferences.
set "PAPER_SETTINGS=%LOCALAPPDATA%\Mixxx Paper"
if exist "%PAPER_SETTINGS%\mixxx.cfg" goto start
echo Preparing the first start...
mkdir "%PAPER_SETTINGS%" 2>nul
copy /y "%~dp0app\paper-defaults.cfg" "%PAPER_SETTINGS%\mixxx.cfg" >nul
rem The skin needs a width of 1400. On a screen that Windows enlarges, Mixxx can draw smaller
rem to get there, but not below the real pixels. The file ends with the [Config] section,
rem where this setting belongs.
set "PAPER_SCALE="
for /f "usebackq delims=" %%S in (`powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0app\paper-scale.ps1"`) do set "PAPER_SCALE=%%S"
if defined PAPER_SCALE (>>"%PAPER_SETTINGS%\mixxx.cfg" echo ScaleFactor %PAPER_SCALE%)
:start
start "" "%~dp0app\mixxx.exe" --settings-path "%PAPER_SETTINGS%" %*
