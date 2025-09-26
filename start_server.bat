@echo off
cd /d "F:\cursor files\Link_Gen"
call venv\Scripts\activate.bat
python -c "import uvicorn; uvicorn.run('main:app', host='127.0.0.1', port=8001)"
pause
