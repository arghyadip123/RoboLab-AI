@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed. Check Python and your internet connection.
  pause
  exit /b 1
)
python run.py
pause
