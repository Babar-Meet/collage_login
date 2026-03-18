@echo off
setlocal enabledelayedexpansion

echo ========================================
echo   College Login - Setup
echo ========================================
echo.

set "SCRIPT_DIR=%~dp0"
set "CONFIG_FILE=%SCRIPT_DIR%config.txt"
set "VENV_DIR=%SCRIPT_DIR%venv"

echo This will configure your login credentials.
echo.

:: Create virtual environment if it doesn't exist
if not exist "%VENV_DIR%" (
    echo Creating virtual environment...
    python -m venv "%VENV_DIR%"
    if errorlevel 1 (
        echo Failed to create virtual environment.
        echo Please ensure Python 3.8+ is installed.
        pause
        exit /b 1
    )
)

:: Install required Python packages into venv
echo Installing required packages (in virtual environment)...
"%VENV_DIR%\Scripts\pip.exe" install -r "%SCRIPT_DIR%requirements.txt"
if errorlevel 1 (
    echo Failed to install requirements.
    pause
    exit /b 1
)
echo.
echo Done! Virtual environment ready.
echo.

:: Run the credential setup script
echo Running credential setup...
echo.
"%VENV_DIR%\Scripts\python.exe" "%SCRIPT_DIR%setup_credentials.py" "%CONFIG_FILE%"

echo.
exit /b 0
