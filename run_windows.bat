@echo off
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Install FFmpeg and ensure ffmpeg.exe is in PATH.
echo Then run: uvicorn app.main:app --host 127.0.0.1 --port 8000
pause
