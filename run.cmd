@echo off
set PYTHONPATH=src
python -m uvicorn qc_api.main:app --host 0.0.0.0 --port 8000