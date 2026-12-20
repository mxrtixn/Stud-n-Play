@echo off
cd /d "%~dp0server"
title Stud'n Play API :8000
"%~dp0.venv\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8000
if errorlevel 1 (
  echo.
  echo The backend exited with an error. Review the messages above.
  pause
)
