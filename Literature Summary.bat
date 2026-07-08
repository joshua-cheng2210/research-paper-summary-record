@echo off
REM ---- Literature Summary launcher (double-click me) ----
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
  echo Python is not installed. Get it from https://www.python.org/downloads/ ^(tick "Add to PATH"^).
  pause
  exit /b
)
python -c "import flask, docx, pdfplumber, requests" 2>nul
if errorlevel 1 (
  echo Installing required packages ^(first run only^)...
  python -m pip install flask python-docx pdfplumber requests
)
echo Starting the Literature Summary app...
echo Keep this window open while you use the website. Close it to stop.
python app.py
pause
