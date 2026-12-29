@echo off
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_app.ps1" %*
if errorlevel 1 (
    echo.
    echo Da xay ra loi khi khoi dong ung dung.
    pause
    exit /b 1
)
