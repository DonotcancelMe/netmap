@echo off
REM Runs a NetMap scan and opens the report in your browser
cd /d "%~dp0"
call .venv\Scripts\activate.bat
set LANGCODE=en
set /p LANGCODE="Language - en (English), es (Espanol), de (Deutsch), uk (Ukrainian) [en]: "
python -m netmap --lang %LANGCODE% --html report.html
if exist report.html start "" report.html
pause
