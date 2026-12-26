@echo off
chcp 65001 > nul
cd /d "%~dp0.."

echo --- Активируем виртуальное окружение: -----
call venv\Scripts\activate.bat

echo --- Восстановим окружение с нуля (импорт): -----
.\venv\Scripts\pip install -r requirements.txt

echo --- Установленные пакеты ---
.\venv\Scripts\pip list

pause
pip install --dry-run -r requirements.txt
pause
