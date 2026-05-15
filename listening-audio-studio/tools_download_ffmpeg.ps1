$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Vendor = Join-Path $Root "vendor"
$ZipPath = Join-Path $Vendor "ffmpeg.zip"
$ExtractDir = Join-Path $Vendor "ffmpeg-download"
$FfmpegExe = Join-Path $Vendor "ffmpeg.exe"

New-Item -ItemType Directory -Force -Path $Vendor | Out-Null

$Url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
Write-Host "Downloading $Url"
Invoke-WebRequest -Uri $Url -OutFile $ZipPath

if (Test-Path $ExtractDir) {
  Remove-Item $ExtractDir -Recurse -Force
}
Expand-Archive -Path $ZipPath -DestinationPath $ExtractDir -Force

$Found = Get-ChildItem -Path $ExtractDir -Recurse -Filter "ffmpeg.exe" | Select-Object -First 1
if (-not $Found) {
  throw "ffmpeg.exe not found in downloaded archive"
}

Copy-Item $Found.FullName $FfmpegExe -Force
Remove-Item $ZipPath -Force
Remove-Item $ExtractDir -Recurse -Force

Write-Host "ffmpeg.exe saved to $FfmpegExe"
