@echo off
cd /d "%~dp0backend"
python --version || (echo Install Python and add it to PATH first. & pause & exit /b 1)
if not exist .venv\Scripts\python.exe python -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
if not exist .env copy .env.example .env
.venv\Scripts\python.exe -c "from pathlib import Path; import secrets; p=Path('.env'); s=p.read_text(); p.write_text(s.replace('replace-with-a-long-random-secret',secrets.token_hex(32)))"
if errorlevel 1 goto fail
echo Setup complete. Paste your new Gemini key in Notepad and save.
notepad .env
pause
exit /b 0
:fail
echo Setup failed. Check the error above.
pause
exit /b 1
