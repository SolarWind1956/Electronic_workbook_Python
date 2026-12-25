:: start_api_silent.bat
@echo off
chcp 65001 > nul

set "PROJECT_ROOT=%~dp0"
set "UVICORN_EXE=%PROJECT_ROOT%venv\Scripts\uvicorn.exe"
set "API_DIR=%PROJECT_ROOT%src\api_code"
set "LOG_FILE=%PROJECT_ROOT%uvicorn.log"

if not exist "%UVICORN_EXE%" (
    echo [ОШИБКА] Не найден uvicorn: %UVICORN_EXE%
    pause
    exit /b 1
)

cd /d "%API_DIR%"
if errorlevel 1 (
    echo [ОШИБКА] Не удалось перейти в %API_DIR%
    pause
    exit /b 1
)

echo --- Запускаем API в фоне (логи пишутся в uvicorn.log) ---
start "FastAPI Silent" /min cmd /c ""%UVICORN_EXE%" main:app --reload > "%LOG_FILE%" 2>&1"

echo --- Готово: http://127.0.0.1:8000/docs ---
echo --- Остановить можно через диспетчер задач или закрыв свёрнутое окно ---
pause