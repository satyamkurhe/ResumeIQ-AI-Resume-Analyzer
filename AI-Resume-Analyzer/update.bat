@echo off
cd /d "%~dp0backend"
if not exist .venv\Scripts\python.exe (echo Existing project environment not found. Run setup.bat. & pause & exit /b 1)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (echo Update failed. & pause & exit /b 1)
echo Update complete. Your .env and database were not changed.
pause
