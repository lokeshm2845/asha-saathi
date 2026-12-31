@echo off
REM Starts the ASHA Saathi PHC server on http://localhost:8000
cd /d "%~dp0"
python -m pip install -q -r requirements.txt
echo.
echo  Open in Chrome or Edge:
echo  Landing page:   http://localhost:8000/
echo  ASHA app:       http://localhost:8000/app/
echo  PHC dashboard:  http://localhost:8000/dashboard/
echo  (Ctrl+C to stop)
echo.
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
