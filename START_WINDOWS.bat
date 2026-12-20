@echo off
setlocal
cd /d "%~dp0"
title Stud'n Play - Deadline Edition
color 0B
echo Stud'n Play - Starting your adventure...
echo No Node.js, npm, or Python package downloads are needed.
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -c "import sys;assert sys.version_info.major == 3 and sys.version_info.minor == 11" >nul 2>nul
  if not errorlevel 1 goto VENV
)
py -3.11 -c "import sys" >nul 2>nul
if not errorlevel 1 goto PY311
py -3 -c "import sys;assert sys.version_info.major == 3 and sys.version_info.minor in range(11,100)" >nul 2>nul
if not errorlevel 1 goto PY
python -c "import sys;assert sys.version_info.major == 3 and sys.version_info.minor in range(11,100)" >nul 2>nul
if not errorlevel 1 goto PYTHON
goto NO_PY
:VENV
".venv\Scripts\python.exe" launch.py --lan %*
goto FINISH
:PY311
py -3.11 launch.py --lan %*
goto FINISH
:PY
py -3 launch.py --lan %*
goto FINISH
:PYTHON
python launch.py --lan %*
goto FINISH
:NO_PY
echo Install Python 3.11+ from https://www.python.org/downloads/ then reopen this file.
echo If Python was just installed, reopen File Explorer or your terminal.
pause
exit /b 1
:FINISH
if errorlevel 1 (
  echo.
  echo Launch failed. The error above explains the problem.
  pause
  exit /b 1
)
exit /b 0
