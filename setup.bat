@echo off
REM NetMap one-click setup for Windows
cd /d "%~dp0"
echo Creating virtual environment...
py -m venv .venv
if errorlevel 1 (
  echo Python launcher "py" not found. Install Python from python.org first.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
echo Installing packages...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Running Milestone 1 tests (failures are expected until you write the code)...
pytest tests\test_localinfo.py -v
echo.
echo Setup done. In a terminal, run  .venv\Scripts\activate  before working.
pause
