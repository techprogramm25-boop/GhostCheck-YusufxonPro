@echo off
chcp 65001 >nul
title Link & Bug Checker
cd /d "%~dp0"

set "PY_CMD="
where py >nul 2>nul && set "PY_CMD=py -3"
if not defined PY_CMD where python >nul 2>nul && set "PY_CMD=python"

if not defined PY_CMD (
    echo [ERROR] Python 3 topilmadi.
    pause
    exit /b 1
)

if /i "%~1"=="on" (
    %PY_CMD% checker.py --on
) else if /i "%~1"=="off" (
    %PY_CMD% checker.py --off
    exit /b 0
)

%PY_CMD% checker.py --check-state
if errorlevel 2 (
    echo [OFF] Plagin ochirilgan. Yoqish uchun on.bat ni bosing.
    timeout /t 3 >nul
    exit /b 0
)

echo ========================================
echo   LINK ^& BUG CHECKER (PRO)
echo ========================================
echo   1 - O'zbekcha (UZB)
echo   2 - English (ENG)
echo ========================================
set /p LANG_CHOICE="Tilni tanlang / Select language [1/2]: "

rem Tilni state.json ga saqlash va 3s fullscreen salom chiqarish
%PY_CMD% checker.py --lang "%LANG_CHOICE%" --check-state >nul 2>nul
%PY_CMD% splash.py --mode on --lang "%LANG_CHOICE%"

echo.
echo   1 - Konsol skaner
echo   2 - Animated Steve/Meme personaj (ekranda)
set /p MODE_CHOICE="Rejim [1/2]: "

if "%MODE_CHOICE%"=="2" (
    set "PYW_CMD=%PY_CMD:python=pythonw%"
    start "" %PYW_CMD% mascot.py
    exit /b 0
)

echo.
echo Sayt URL kiriting yoki papka uchun bosh qoldiring / "yoq":
set /p TARGET="URL: "

%PY_CMD% checker.py --lang "%LANG_CHOICE%" "%TARGET%"
pause
