@echo off
cd /d "%~dp0"
where ollama >nul 2>nul
if errorlevel 1 (echo Ollama nicht gefunden. PC neu starten, sonst antwortet die KI nicht.) else (echo Lade KI-Modell, beim ersten Mal dauert das... & ollama pull llama3.2)
if not exist .venv\Scripts\python.exe py -m venv .venv || goto err
echo Installiere Programmteile...
.venv\Scripts\python -m pip install -q -r requirements.txt || goto err
echo Fertig! Dieses Fenster offen lassen.
start "" http://127.0.0.1:8765
.venv\Scripts\python main.py
:err
pause
