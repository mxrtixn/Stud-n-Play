@echo off
setlocal
cd /d "%~dp0"
echo Optional speech and semantic models - requires internet and about 1 GB for default weights.
echo This is NOT required to run Stud'n Play.
if not exist ".venv\Scripts\python.exe" (
  py -3.11 -m venv .venv
  if errorlevel 1 goto FAIL
)
".venv\Scripts\python.exe" -c "import sys; assert (3,10) <= sys.version_info[:2] < (3,13)" >nul 2>nul
if errorlevel 1 (
  echo Optional AI requires a Python 3.11 or 3.12 virtual environment. Existing environment was not modified.
  goto FAIL
)
".venv\Scripts\python.exe" -m pip install -r server\requirements-ai-optional.txt
if errorlevel 1 goto FAIL
".venv\Scripts\python.exe" server\prepare_models.py %*
if errorlevel 1 goto FAIL
echo Installation finished. Enable the corresponding HF flags in .env and restart.
pause
exit /b 0
:FAIL
echo Optional install failed. The normal launcher still works.
pause
exit /b 1
