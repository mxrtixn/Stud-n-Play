@echo off
cd /d "%~dp0"
choice /M "Reset Hamza administrator password"
if errorlevel 2 exit /b 0
call START_WINDOWS.bat --reset-admin
pause
