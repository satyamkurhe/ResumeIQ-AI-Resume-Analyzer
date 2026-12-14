@echo off
cd /d "%~dp0backend"
if not exist .venv\Scripts\python.exe (echo Run setup.bat first. & pause & exit /b 1)
.venv\Scripts\python.exe -c "from dotenv import load_dotenv; import os; from pymongo import MongoClient; load_dotenv('.env'); MongoClient(os.getenv('MONGO_URI'),serverSelectionTimeoutMS=3000).admin.command('ping')"
if errorlevel 1 (echo MongoDB unavailable. Start the MongoDB service and retry. & pause & exit /b 1)
echo Open http://localhost:5000 in your browser.
.venv\Scripts\python.exe app.py
pause
