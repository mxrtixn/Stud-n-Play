@echo off
cd /d "%~dp0web"
title Stud'n Play Web :3000
call npm run dev
if errorlevel 1 (
  echo.
  echo The website exited with an error. Review the messages above.
  pause
)
