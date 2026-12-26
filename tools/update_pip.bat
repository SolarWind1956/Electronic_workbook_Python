::update_pip.bat
@echo off
chcp 65001 > nul

cd /d "%~dp0.."

:: Проверяем наличие venv
if not exist "venv\Scripts\pip.exe" (
    echo Ошибка: виртуальное окружение venv не найдено!
    pause
    exit /b
)

echo --- Обновляем pip ---

venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\pip.exe --version
pause
echo --- Обновляем requirements.txt ---
venv\Scripts\pip.exe freeze > requirements.txt

echo --- Готово! ---
pause
