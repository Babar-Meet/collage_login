@echo off
setlocal

echo ========================================
echo   College Login
echo ========================================
echo.

set "SCRIPT_DIR=%~dp0"
set "CONFIG_FILE=%SCRIPT_DIR%config.txt"
set "VENV_DIR=%SCRIPT_DIR%venv"

:: Check if virtual environment exists
if not exist "%VENV_DIR%" (
    echo Error: Virtual environment not found!
    echo Please run setup.bat first to install dependencies.
    echo.
    pause
    exit /b 1
)

:: Check if config file exists
if not exist "%CONFIG_FILE%" (
    echo Error: config.txt not found!
    echo Please run setup.bat first to configure your credentials.
    echo.
    set /p RUN_SETUP="Would you like to run setup.bat now? (Y/N): "
    if /i "%RUN_SETUP%"=="Y" (
        call "%SCRIPT_DIR%setup.bat"
        if errorlevel 1 exit /b 1
    ) else (
        echo.
        pause
        exit /b 1
    )
)

echo Starting...
echo.

"%VENV_DIR%\Scripts\python.exe" "%SCRIPT_DIR%login_script.py"

echo.
echo Done.
echo.

exit /b 0
