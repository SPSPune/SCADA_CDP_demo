@echo off
title Continuous Distillation Dashboard

REM Use Python to get the local IP address safely
for /f "delims=" %%i in ('python -c "import socket; print(socket.gethostbyname(socket.gethostname()))"') do set LOCAL_IP=%%i

REM Display detected IP
echo Found local IP: %LOCAL_IP%

REM Activate the virtual environment
call venv\Scripts\activate

REM Open correct IP in browser
start http://%LOCAL_IP%:8501

REM Run the Streamlit app
streamlit run cdp.py --server.address=0.0.0.0 --server.port=8501 --server.headless true

pause
