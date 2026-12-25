@echo off
chcp 65001 > nul

set "PROJECT_ROOT=%~dp0"
set "VENV_ACTIVATE=%PROJECT_ROOT%venv\Scripts\activate.bat"
set "UVICORN_EXE=%PROJECT_ROOT%venv\Scripts\uvicorn.exe"
set "API_DIR=%PROJECT_ROOT%src\api_code"

if not exist "%UVICORN_EXE%" (
    echo [ОШИБКА] Не найден uvicorn: %UVICORN_EXE%
    pause
    exit /b 1
)

echo --- Активируем виртуальное окружение (Python 3.15) ---
call "%VENV_ACTIVATE%"

echo --- Переходим в папку api_code ---
cd /d "%API_DIR%"
if errorlevel 1 (
    echo [ОШИБКА] Не удалось перейти в %API_DIR%
    pause
    exit /b 1
)

echo --- Запускаем API (перезагрузка ASGI-сервера) ---
start "FastAPI Uvicorn" "%UVICORN_EXE%" main:app --reload

echo --- Откройте браузер и введите в адресной строке http://127.0.0.1:8000/docs ---
echo --- Чтобы остановить сервер, закройте окно Uvicorn или нажмите Ctrl+C в нём ---
pause