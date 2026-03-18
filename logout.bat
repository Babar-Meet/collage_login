@echo off
setlocal

echo ========================================
echo   College Logout
echo ========================================
echo.

set "SCRIPT_DIR=%~dp0"
set "VENV_DIR=%SCRIPT_DIR%venv"

:: Check if virtual environment exists
if not exist "%VENV_DIR%" (
    echo Error: Virtual environment not found!
    echo Please run setup.bat first to install dependencies.
    echo.
    pause
    exit /b 1
)

"%VENV_DIR%\Scripts\python.exe" "%~dp0login_script.py" logout

echo.
echo Done.
echo.

exit /b 0
