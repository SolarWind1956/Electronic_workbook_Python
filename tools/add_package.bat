@echo off
chcp 65001 > nul

cd /d "%~dp0.."

:: Проверяем наличие venv
if not exist "venv\Scripts\pip.exe" (
    echo Ошибка: виртуальное окружение venv не найдено!
    pause
    exit /b
)

:: Запрашиваем имя пакета у пользователя
set /p PKG_NAME="Введите имя пакета (например, spyder-kernels или numpy==2.1.0): "

if "%PKG_NAME%"=="" (
    echo Имя пакета не введено. Отмена.
    pause
    exit /b
)

echo --- Устанавливаем %PKG_NAME% ---
venv\Scripts\pip.exe install %PKG_NAME%

pause
echo --- Обновляем requirements.txt ---
venv\Scripts\pip.exe freeze > requirements.txt

echo --- Готово! ---
pause
