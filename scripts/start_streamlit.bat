@echo off
cd /d %~dp0..
echo Installing Streamlit requirements...
python -m pip install -r requirements.txt
echo Starting Cluck and Crust Streamlit web app on http://localhost:8501
python -m streamlit run streamlit_app.py
pause
