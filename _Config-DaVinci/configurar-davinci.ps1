# Configura o DaVinci Resolve para os anuncios do Chaos Racing:
#  - instala o script "Novo Projeto 9x16" no menu Workspace > Scripts
#  - instala fontes gratuitas (Google Fonts, licenca OFL) no estilo de video de games
#  - cria a pasta de exportacao
$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot

# 1. Script do Resolve
$scripts = Join-Path $env:APPDATA 'Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility'
New-Item -ItemType Directory -Force $scripts | Out-Null
Copy-Item (Join-Path $src 'Chaos Racing - Novo Projeto 9x16.lua') $scripts -Force
Write-Host "Script instalado em $scripts" -ForegroundColor Green

# 2. Fontes (instalacao por usuario, sem admin)
$fonts = @{
  'Bangers'      = 'https://github.com/google/fonts/raw/main/ofl/bangers/Bangers-Regular.ttf'
  'Luckiest Guy' = 'https://github.com/google/fonts/raw/main/apache/luckiestguy/LuckiestGuy-Regular.ttf'
  'Anton'        = 'https://github.com/google/fonts/raw/main/ofl/anton/Anton-Regular.ttf'
  'Lilita One'   = 'https://github.com/google/fonts/raw/main/ofl/lilitaone/LilitaOne-Regular.ttf'
}
$fontDir = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
New-Item -ItemType Directory -Force $fontDir | Out-Null
$reg = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
foreach ($n in $fonts.Keys) {
  $file = Join-Path $fontDir ([IO.Path]::GetFileName($fonts[$n]))
  if ((Test-Path $file) -and (Get-Item $file).Length -lt 10KB) { Remove-Item $file -Force }
  for ($try = 1; -not (Test-Path $file) -and $try -le 4; $try++) {
    try { Invoke-WebRequest -Uri $fonts[$n] -OutFile $file -UseBasicParsing }
    catch { if (Test-Path $file) { Remove-Item $file -Force }; Write-Host "Tentativa $try falhou ($n), repetindo..."; Start-Sleep 3 }
  }
  if (-not (Test-Path $file)) { Write-Host "Nao foi possivel baixar $n" -ForegroundColor Red; continue }
  New-ItemProperty -Path $reg -Name "$n (TrueType)" -Value $file -PropertyType String -Force | Out-Null
  Write-Host "Fonte instalada: $n" -ForegroundColor Green
}

# 3. Pastas de gravacao (OBS) e exportacao
New-Item -ItemType Directory -Force (Join-Path $env:USERPROFILE 'Videos\Anuncios\FASTFOOD\Gravacoes'), (Join-Path $env:USERPROFILE 'Videos\Anuncios\Chaos-Racing\Exportados') | Out-Null

# 4. Atualiza o perfil do OBS (pasta de gravacao nova)
$obsProf = Join-Path $env:APPDATA 'obs-studio\basic\profiles\ChaosRacing'
$obsIni  = Join-Path $src '..\_Config-OBS\Perfil - Chaos Racing Gameplay\basic.ini'
if ((Test-Path $obsProf) -and (Test-Path $obsIni) -and -not (Get-Process obs64 -ErrorAction SilentlyContinue)) {
  Copy-Item $obsIni (Join-Path $obsProf 'basic.ini') -Force
  Write-Host 'Perfil do OBS atualizado (grava em Videos\Anuncios\FASTFOOD\Gravacoes).' -ForegroundColor Green
}
Write-Host ''
Write-Host 'Pronto. Reinicie o DaVinci Resolve se estiver aberto.' -ForegroundColor Green
