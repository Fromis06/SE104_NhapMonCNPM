@echo off
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_app.ps1" -NoDocker %*
if errorlevel 1 (
    echo.
    echo Da xay ra loi khi khoi dong ung dung (che do khong dung Docker).
    pause
    exit /b 1
)
