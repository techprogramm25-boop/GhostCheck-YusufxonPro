@echo off
chcp 65001 >nul
title Link & Bug Checker
cd /d "%~dp0"

set "PY_CMD="
where py >nul 2>nul && set "PY_CMD=py -3"
if not defined PY_CMD where python >nul 2>nul && set "PY_CMD=python"

if not defined PY_CMD (
    echo [ERROR] Python 3 not found / Python 3 topilmadi.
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
    echo [OFF] Plugin is disabled / Plagin ochirilgan. Run on.bat to enable.
    timeout /t 3 >nul
    exit /b 0
)

echo ========================================
echo   LINK ^& BUG CHECKER (PRO)
echo ========================================
echo   1 - O'zbekcha (UZB)
echo   2 - English (ENG)
echo ========================================
set /p LANG_CHOICE="Select language / Tilni tanlang [1/2]: "

echo.
echo Enter URL (e.g. https://example.com) or leave empty / "no" / "yoq" for folder scan:
set /p TARGET="URL: "

%PY_CMD% checker.py --lang "%LANG_CHOICE%" "%TARGET%"
pause
