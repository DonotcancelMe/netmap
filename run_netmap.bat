@echo off
REM Runs a NetMap scan and opens the report in your browser
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python -m netmap --html report.html
if exist report.html start "" report.html
pause
