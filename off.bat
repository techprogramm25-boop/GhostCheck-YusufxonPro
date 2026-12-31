@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "PY_CMD="
where py >nul 2>nul && set "PY_CMD=py -3"
if not defined PY_CMD where python >nul 2>nul && set "PY_CMD=python"

if defined PY_CMD (
    %PY_CMD% checker.py --off
    %PY_CMD% splash.py --mode off
)

echo [OFF] Link & Bug Checker disabled / Ochirildi.
timeout /t 2 >nul
