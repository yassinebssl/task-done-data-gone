@echo off
rem Starts the live demo on http://127.0.0.1:8020 (Windows). Double-click works.
cd /d "%~dp0\.."
.venv\Scripts\python.exe -m auditlab.live --port 8020
pause
