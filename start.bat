@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -m venv .venv || goto :fail
.venv\Scripts\python.exe -m pip install -q -r requirements.txt || goto :fail
echo Open http://127.0.0.1:5000 in your browser. Press Ctrl+C to stop.
.venv\Scripts\python.exe app.py
goto :eof
:fail
echo Setup failed. Read the error above.
pause
