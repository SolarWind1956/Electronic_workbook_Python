:: install_flake8_ext.bat
@echo off
chcp 65001 >nul
setlocal

set "SCRIPT_DIR=%~dp0"
if "%SCRIPT_DIR:~-1%"=="\" set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

for %%I in ("%SCRIPT_DIR%\..") do set "CHAPTER_DIR=%%~fI"

set "FLAKE8_EXT_SRC=%SCRIPT_DIR%\flake8_ext.py"
set "SITE_PKG=%CHAPTER_DIR%\venv\Lib\site-packages"
set "FLAKE8_EXT_DST=%SITE_PKG%\flake8_ext.py"

echo Глава:        "%CHAPTER_DIR%"
echo Источник:     "%FLAKE8_EXT_SRC%"
echo Назначение:   "%SITE_PKG%"
echo.

if not exist "%FLAKE8_EXT_SRC%" (
    echo [ОШИБКА] Не найден flake8_ext.py в папке tools.
    pause
    exit /b 1
)

if not exist "%SITE_PKG%" (
    echo [ОШИБКА] Не найдена папка site-packages. Сначала создайте venv для главы.
    pause
    exit /b 1
)

copy /Y "%FLAKE8_EXT_SRC%" "%FLAKE8_EXT_DST%" >nul
if errorlevel 1 (
    echo [ОШИБКА] Не удалось скопировать flake8_ext.py.
    pause
    exit /b 1
)

echo [OK] flake8_ext.py скопирован в site-packages.
echo Не забудьте перезапустить ядро / консоль, если она уже была открыта.
pause