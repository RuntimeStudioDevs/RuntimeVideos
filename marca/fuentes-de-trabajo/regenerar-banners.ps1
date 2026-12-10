# Regenera los banners de la marca RuntimeVideos con FFmpeg (requiere FFmpeg con librsvg).
# Uso (desde la raíz del repositorio):  powershell -ExecutionPolicy Bypass -File marca\fuentes-de-trabajo\regenerar-banners.ps1
# Las fuentes Segoe UI se copian temporalmente desde C:\Windows\Fonts (no se guardan en el repo por licencia).
$ErrorActionPreference = "Stop"
$raiz = Resolve-Path "$PSScriptRoot\..\.."
$trabajo = Join-Path $env:TEMP "rtv-marca"
New-Item -ItemType Directory -Force $trabajo | Out-Null
Copy-Item "$PSScriptRoot\*.txt" $trabajo -Force
Copy-Item "C:\Windows\Fonts\segoeui.ttf" "$trabajo\f_reg.ttf" -Force
Copy-Item "C:\Windows\Fonts\segoeuisl.ttf" "$trabajo\f_light.ttf" -Force
Push-Location $trabajo
try {
  ffmpeg -v error -y -width 1800 -height 1092 -i "$raiz\marca\logo\runtimevideos-isotipo-neon.svg" -frames:v 1 -pix_fmt rgba iso.png
  Copy-Item "$raiz\marca\logo\runtimevideos-wordmark-neon.png" wordmark.png -Force
  ffmpeg -v error -y -f lavfi -i nullsrc -i iso.png -i wordmark.png -/filter_complex banner.filtro.txt -map "[out]" -frames:v 1 "$raiz\marca\banners\runtimevideos-banner.png"
  ffmpeg -v error -y -f lavfi -i nullsrc -i iso.png -i wordmark.png -/filter_complex social-preview.filtro.txt -map "[out]" -frames:v 1 "$raiz\marca\banners\runtimevideos-social-preview.png"
  Write-Host "Banners regenerados en marca\banners\"
} finally { Pop-Location }
