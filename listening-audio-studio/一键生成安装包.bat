@echo off
setlocal
cd /d "%~dp0"

echo.
echo ========================================
echo  听力音频工坊 - 一键生成安装包
echo ========================================
echo.
echo 这个脚本会自动准备打包环境并生成安装包。
echo 过程中请不要关闭这个黑色窗口。
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0one_click_build.ps1"
if errorlevel 1 (
  echo.
  echo 生成失败。请把这个黑色窗口里的错误拍照发给开发者。
  pause
  exit /b 1
)

echo.
echo 生成完成。
echo 安装包位置：
echo %~dp0installer_output\听力音频工坊-Setup.exe
echo.
pause
