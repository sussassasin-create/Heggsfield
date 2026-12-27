#!/usr/bin/env bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo "Install FFmpeg using your system package manager."
echo "Start with: uvicorn app.main:app --host 127.0.0.1 --port 8000"
