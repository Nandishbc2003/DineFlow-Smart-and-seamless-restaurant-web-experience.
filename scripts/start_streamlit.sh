#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
python3 -m pip install -r requirements.txt
echo "Starting Cluck & Crust Streamlit web app on http://localhost:8501"
python3 -m streamlit run streamlit_app.py
