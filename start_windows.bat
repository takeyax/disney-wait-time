@echo off
cd /d "%~dp0"
where py >nul 2>&1
if %errorlevel%==0 (
  start "" http://localhost:8000
  py server.py
) else (
  start "" http://localhost:8000
  python server.py
)
pause
