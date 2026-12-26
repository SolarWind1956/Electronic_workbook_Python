@echo off
chcp 65001 > nul
cd /d "%~dp0.."

if exist "venv\" (
    echo Внимание: папка venv уже существует!
    echo Если нужно пересоздать окружение, сперва закройте Spyder и удалите папку venv.
    pause
    exit /b
)

echo --- Доступные версии Python ---
py -0p

echo --- Создаем виртуальное окружение (Python 3.15) ---
py -m venv venv

py --list-paths
pause


