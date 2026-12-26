:: install_lab_utils.bat
@echo off
chcp 65001 >nul
setlocal

set "SCRIPT_DIR=%~dp0"
if "%SCRIPT_DIR:~-1%"=="\" set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

for %%I in ("%SCRIPT_DIR%\..") do set "CHAPTER_DIR=%%~fI"

set "PTH_SRC=%SCRIPT_DIR%\lab_utils.pth"
set "SITE_PKG=%CHAPTER_DIR%\venv\Lib\site-packages"
set "PTH_DST=%SITE_PKG%\lab_utils.pth"

echo Глава:        "%CHAPTER_DIR%"
echo Источник:     "%PTH_SRC%"
echo Назначение:   "%SITE_PKG%"
echo.

if not exist "%PTH_SRC%" (
    echo [ОШИБКА] Не найден lab_utils.pth в папке tools.
    pause
    exit /b 1
)

if not exist "%SITE_PKG%" (
    echo [ОШИБКА] Не найдена папка site-packages. Сначала создайте venv для главы.
    pause
    exit /b 1
)

copy /Y "%PTH_SRC%" "%PTH_DST%" >nul
if errorlevel 1 (
    echo [ОШИБКА] Не удалось скопировать lab_utils.pth.
    pause
    exit /b 1
)

echo [OK] lab_utils.pth скопирован в site-packages.
echo Не забудьте перезапустить ядро / консоль, если она уже была открыта.
pause