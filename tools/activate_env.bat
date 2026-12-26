@echo off
chcp 65001 > nul
cd /d "%~dp0.."
echo --- Активируем виртуальное окружение (Python 3.15) ---

cmd /k "venv\Scripts\activate.bat"
py --list-paths
venv\Scripts\python --version

pause
