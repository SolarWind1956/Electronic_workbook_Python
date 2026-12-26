@echo off
chcp 65001 > nul
cd /d "%~dp0.."
echo --- Активируем виртуальную среду ---
call venv\Scripts\activate.bat

echo --- Установим самую новую версию без указания номера: -----
.\venv\Scripts\pip install requests
.\venv\Scripts\pip show requests

python -c "import requests; print(requests.__version__, requests.__file__)"

echo --- Установленные пакеты ---
.\venv\Scripts\pip list

echo --- Обновляем requirements.txt ---
venv\Scripts\pip.exe freeze > requirements.txt

pause
