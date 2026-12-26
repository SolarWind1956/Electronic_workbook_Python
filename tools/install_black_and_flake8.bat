@echo off
chcp 65001 > nul
cd /d "%~dp0.."
echo --- Активируем виртуальное окружение (Python 3.15) ---
cmd /k "venv\Scripts\activate.bat"

venv\Scripts\python.exe -m pip install --upgrade pip

venv\Scripts\pip install flake8
venv\Scripts\pip install black
venv\Scripts\pip install autopep8

pause