@echo off
cd /d %~dp0..
echo Starting Cluck and Crust on http://localhost:8000
python backend\run.py
pause
