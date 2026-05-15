@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo  Listening Audio Studio - Build Installer
echo ========================================
echo.
echo Please keep this window open.
echo A log file will be saved as build_log.txt
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0one_click_build.ps1" > "%~dp0build_log.txt" 2>&1
set EXITCODE=%ERRORLEVEL%

type "%~dp0build_log.txt"
echo.

if not "%EXITCODE%"=="0" (
  echo Build failed.
  echo Please send build_log.txt to the developer.
  pause
  exit /b %EXITCODE%
)

echo Build completed.
echo Installer:
echo %~dp0installer_output\听力音频工坊-Setup.exe
pause
