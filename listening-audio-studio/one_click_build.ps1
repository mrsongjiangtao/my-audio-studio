$ErrorActionPreference = "Stop"

Set-Location -Path $PSScriptRoot

$Downloads = Join-Path $PSScriptRoot ".build-downloads"
$Vendor = Join-Path $PSScriptRoot "vendor"
New-Item -ItemType Directory -Force -Path $Downloads | Out-Null
New-Item -ItemType Directory -Force -Path $Vendor | Out-Null

function Write-Step($Text) {
  Write-Host ""
  Write-Host "==> $Text"
}

function Find-Python {
  $candidates = @(
    "$env:LocalAppData\Programs\Python\Python312\python.exe",
    "$env:LocalAppData\Programs\Python\Python311\python.exe",
    "$env:ProgramFiles\Python312\python.exe",
    "$env:ProgramFiles\Python311\python.exe"
  )

  foreach ($candidate in $candidates) {
    if (Test-Path $candidate) {
      return $candidate
    }
  }

  $command = Get-Command python -ErrorAction SilentlyContinue
  if ($command) {
    return $command.Source
  }

  return $null
}

function Ensure-Python {
  $python = Find-Python
  if ($python) {
    Write-Host "Python found: $python"
    return $python
  }

  Write-Step "正在自动安装 Python"
  $installer = Join-Path $Downloads "python-3.12.8-amd64.exe"
  $url = "https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe"
  Invoke-WebRequest -Uri $url -OutFile $installer

  Start-Process -FilePath $installer -ArgumentList "/quiet InstallAllUsers=0 PrependPath=1 Include_test=0 Include_launcher=1" -Wait

  $python = Find-Python
  if (-not $python) {
    throw "Python 自动安装后仍然找不到 python.exe。请重启电脑后再双击 一键生成安装包.bat。"
  }

  Write-Host "Python installed: $python"
  return $python
}

function Find-Iscc {
  $candidates = @(
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
    "$env:LocalAppData\Programs\Inno Setup 6\ISCC.exe"
  )

  foreach ($candidate in $candidates) {
    if (Test-Path $candidate) {
      return $candidate
    }
  }

  $command = Get-Command iscc -ErrorAction SilentlyContinue
  if ($command) {
    return $command.Source
  }

  return $null
}

function Ensure-InnoSetup {
  $iscc = Find-Iscc
  if ($iscc) {
    Write-Host "Inno Setup found: $iscc"
    return $iscc
  }

  Write-Step "正在自动安装 Inno Setup"
  $installer = Join-Path $Downloads "innosetup.exe"
  $url = "https://files.jrsoftware.org/is/6/innosetup-6.3.3.exe"
  Invoke-WebRequest -Uri $url -OutFile $installer

  Start-Process -FilePath $installer -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER" -Wait

  $iscc = Find-Iscc
  if (-not $iscc) {
    throw "Inno Setup 自动安装后仍然找不到 ISCC.exe。"
  }

  Write-Host "Inno Setup installed: $iscc"
  return $iscc
}

function Ensure-Ffmpeg {
  $ffmpeg = Join-Path $Vendor "ffmpeg.exe"
  if (Test-Path $ffmpeg) {
    Write-Host "ffmpeg found: $ffmpeg"
    return
  }

  Write-Step "正在下载 ffmpeg"
  $zipPath = Join-Path $Downloads "ffmpeg.zip"
  $extractDir = Join-Path $Downloads "ffmpeg"
  $url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
  Invoke-WebRequest -Uri $url -OutFile $zipPath

  if (Test-Path $extractDir) {
    Remove-Item $extractDir -Recurse -Force
  }
  Expand-Archive -Path $zipPath -DestinationPath $extractDir -Force

  $found = Get-ChildItem -Path $extractDir -Recurse -Filter "ffmpeg.exe" | Select-Object -First 1
  if (-not $found) {
    throw "下载包里没有找到 ffmpeg.exe。"
  }

  Copy-Item $found.FullName $ffmpeg -Force
  Write-Host "ffmpeg ready: $ffmpeg"
}

$python = Ensure-Python
$iscc = Ensure-InnoSetup
Ensure-Ffmpeg

Write-Step "正在安装 Python 依赖"
& $python -m pip install --upgrade pip
& $python -m pip install -r requirements.txt

Write-Step "正在打包软件 EXE"
& $python -m PyInstaller app.spec --clean --noconfirm

Write-Step "正在生成安装包"
& $iscc installer\setup.iss

Write-Step "全部完成"
Write-Host "安装包位置：$(Join-Path $PSScriptRoot 'installer_output\听力音频工坊-Setup.exe')"
