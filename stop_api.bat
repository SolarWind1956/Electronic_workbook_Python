:: stop_api.bat
@echo off
taskkill /FI "WINDOWTITLE eq FastAPI Silent*" /T /F > nul 2>&1
echo --- Попытка остановки выполнена ---
pause