@echo off
set OLLAMA_MODELS=F:\OllamaModels
start "Ollama Local AI" cmd /k "ollama serve"
timeout /t 3 >nul
start "Police Station Server" cmd /k "F: && cd F:\SOS_Project && python police_station.py"
timeout /t 2 >nul
start http://127.0.0.1:5000
F:
cd F:\SOS_Project
python sos_kiosk.py