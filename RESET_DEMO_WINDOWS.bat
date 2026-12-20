@echo off
cd /d "%~dp0"
choice /M "Reset demo student passwords"
if errorlevel 2 exit /b 0
call START_WINDOWS.bat --reset-demo
pause
