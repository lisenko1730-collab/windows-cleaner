@echo off
cd /d "%~dp0"

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
    echo Python not found.
    pause
    exit /b 1
)

if not exist "%~dp0cleaner.py" (
    echo cleaner.py not found in: %~dp0
    pause
    exit /b 1
)

%PY% "%~dp0cleaner.py"
echo.
echo Exit code: %errorlevel%
pause