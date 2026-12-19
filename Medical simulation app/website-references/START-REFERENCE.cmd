@echo off
cd /d "%~dp0"
echo Open http://127.0.0.1:8764 after the server starts.
echo Close this window or press Ctrl+C to stop.
python preview.py
pause
