@echo off
cd /d "%~dp0"
set PYTHONPATH=%CD%
set PORT=8010
if not "%~1"=="" set PORT=%~1
echo Starting SkyClaim API at http://127.0.0.1:%PORT%
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port %PORT%
pause
