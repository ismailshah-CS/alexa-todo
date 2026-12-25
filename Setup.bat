@echo off
setlocal
where python >nul 2>nul
if errorlevel 1 (
    echo Python 3.10+ is required. Install it from https://www.python.org/downloads/ and check "Add python.exe to PATH".
    pause
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install-shortcut.ps1"

where pythonw >nul 2>nul
if errorlevel 1 (
    start "" python "%~dp0popup.pyw"
) else (
    start "" pythonw "%~dp0popup.pyw"
)
