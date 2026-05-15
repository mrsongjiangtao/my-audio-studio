@echo off
setlocal

cd /d "%~dp0"

echo.
echo ========================================
echo  听力音频工坊 - Windows 构建脚本
echo ========================================
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0one_click_build.ps1" > "%~dp0build_log.txt" 2>&1
set EXITCODE=%ERRORLEVEL%
type "%~dp0build_log.txt"
echo.
if not "%EXITCODE%"=="0" (
  echo 构建失败。请把 build_log.txt 发给开发者。
  pause
  exit /b %EXITCODE%
)
echo.
echo 完成。
echo 安装包位置：installer_output\听力音频工坊-Setup.exe
pause
exit /b 0

where python >nul 2>nul
if errorlevel 1 (
  echo 未找到 Python。请先安装 Python 3.11 或 3.12，并勾选 Add python.exe to PATH。
  pause
  exit /b 1
)

python -m pip install --upgrade pip
if errorlevel 1 goto failed

python -m pip install -r requirements.txt
if errorlevel 1 goto failed

if not exist vendor mkdir vendor
if not exist vendor\ffmpeg.exe (
  echo.
  echo 正在下载 ffmpeg.exe...
  powershell -ExecutionPolicy Bypass -File tools_download_ffmpeg.ps1
  if errorlevel 1 goto failed
)

echo.
echo 正在打包 EXE...
python -m PyInstaller app.spec --clean --noconfirm
if errorlevel 1 goto failed

where iscc >nul 2>nul
if errorlevel 1 (
  echo.
  echo 已生成可运行程序：dist\听力音频工坊\听力音频工坊.exe
  echo.
  echo 未找到 Inno Setup 的 iscc 命令，所以暂时没有生成安装包。
  echo 请安装 Inno Setup 后重新运行本脚本，或直接使用上面的 exe 文件夹。
  pause
  exit /b 0
)

echo.
echo 正在生成安装包...
iscc installer\setup.iss
if errorlevel 1 goto failed

echo.
echo 完成。
echo 安装包位置：installer_output\听力音频工坊-Setup.exe
pause
exit /b 0

:failed
echo.
echo 构建失败。请把上面的错误截图发给开发者。
pause
exit /b 1
