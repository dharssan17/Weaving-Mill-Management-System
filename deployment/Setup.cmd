@echo off
cd /d "%~dp0"
python -m venv .venv || goto failed
.venv\Scripts\python.exe -m pip install -r bot-backend\requirements.txt || goto failed
.venv\Scripts\python.exe bot-backend\services\semantic_intent.py || goto failed
pushd backend
call npm ci --omit=dev --no-audit --no-fund
if errorlevel 1 goto failed
popd
.venv\Scripts\python.exe mill.py setup || goto failed
echo Setup complete. Open Start Mill.cmd to use the application.
pause
exit /b 0
:failed
echo Setup failed. Check the message above and run Setup again.
pause
exit /b 1
