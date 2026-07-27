@echo off
setlocal
title Zapret Launcher - Build EXE
echo.
echo  === Zapret Launcher - Build Script ===
echo.

cd /d "%~dp0"

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found in PATH!
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during install.
    echo.
    pause
    start https://www.python.org/downloads/
    exit /b 1
)

echo [OK] Python found:
python --version
echo.

echo [1/4] Installing dependencies...
python -m pip install --upgrade pip --quiet
if exist requirements.txt (
    python -m pip install -r requirements.txt --quiet
) else (
    python -m pip install pillow pystray pyinstaller --quiet
)
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)
echo [OK] Dependencies installed.
echo.

echo [2/4] Cleaning old build artifacts...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo [OK] Cleaned.
echo.

echo [3/4] Building EXE (via ZapretLauncher.spec)...
if exist icon.ico (
    echo   Using icon.ico
) else (
    echo   No icon.ico found - building without a custom icon.
)
python -m PyInstaller --clean --noconfirm ZapretLauncher.spec

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Build failed. See errors above.
    pause
    exit /b 1
)

echo.
if not exist dist\ZapretLauncher.exe (
    echo [ERROR] Build reported success but dist\ZapretLauncher.exe is missing.
    pause
    exit /b 1
)

echo [4/4] Done! EXE is ready.
echo.
echo File: dist\ZapretLauncher.exe
echo Run as Administrator! (WinDivert requires elevated rights)
echo.

explorer dist
pause
