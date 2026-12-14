# Instala o perfil "Shorts Vertical" e a colecao de cenas "Shorts Vertical" no OBS, sem mexer no perfil do Chaos Racing.
# Grava em pe, 2160x3840 a 60 quadros, HEVC NVENC quase sem perda, sem audio (o som entra na montagem).
# Guia: docs/12-camera-efeitos-e-gravacao-vertical.md, secao 3.
#
# Uso:  powershell -ExecutionPolicy Bypass -File instalar-shorts-vertical.ps1
# Teste sem tocar no OBS de verdade:  -ConfigOBS <pasta> -SemAtalho
param(
  [string]$ConfigOBS = (Join-Path $env:APPDATA 'obs-studio'),
  [string]$PastaGravacao = (Join-Path ([Environment]::GetFolderPath('MyVideos')) 'Shorts\Gravacoes'),
  [string]$ObsExe = 'C:\Program Files\obs-studio\bin\64bit\obs64.exe',
  [switch]$SemAtalho
)
$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot

if (Get-Process obs64 -ErrorAction SilentlyContinue) {
  Write-Host 'Feche o OBS antes de rodar este script.' -ForegroundColor Red; exit 1
}

# OBS 30.2 em diante: encoder novo da NVIDIA e MP4 hibrido (nao perde o arquivo se travar).
# Versoes antigas: encoder antigo e MKV (tambem nao perde o arquivo).
$encoder = 'obs_nvenc_hevc_tex'; $formato = 'hybrid_mp4'
if (Test-Path $ObsExe) {
  $v = [version](Get-Item $ObsExe).VersionInfo.ProductVersion.Split(' ')[0].Split('-')[0]
  if ($v -lt [version]'30.2') { $encoder = 'jim_hevc_nvenc'; $formato = 'mkv' }
  Write-Host "OBS $v encontrado: encoder $encoder, formato $formato"
} else {
  Write-Host "OBS nao encontrado em $ObsExe; usando os valores do OBS 30.2 em diante." -ForegroundColor Yellow
}

$prof = Join-Path $ConfigOBS 'basic\profiles\ShortsVertical'
$scn  = Join-Path $ConfigOBS 'basic\scenes'
New-Item -ItemType Directory -Force $prof, $scn, $PastaGravacao | Out-Null

$ini = Get-Content (Join-Path $src 'Perfil - Shorts Vertical\basic.ini') -Encoding UTF8 | ForEach-Object {
  if ($_ -eq 'RecFilePath=PASTA_DE_GRAVACAO') { 'RecFilePath=' + $PastaGravacao.Replace('\', '\\') }
  elseif ($_ -like 'RecEncoder=*') { "RecEncoder=$encoder" }
  elseif ($_ -like 'RecFormat2=*') { "RecFormat2=$formato" }
  else { $_ }
}
$utf8 = New-Object Text.UTF8Encoding $false
[IO.File]::WriteAllLines((Join-Path $prof 'basic.ini'), [string[]]$ini, $utf8)
Copy-Item (Join-Path $src 'Perfil - Shorts Vertical\recordEncoder.json') (Join-Path $prof 'recordEncoder.json') -Force
Copy-Item (Join-Path $src 'Cenas - Shorts Vertical.json') (Join-Path $scn 'ShortsVertical.json') -Force

if (-not $SemAtalho -and (Test-Path $ObsExe)) {
  $lnk = Join-Path ([Environment]::GetFolderPath('Desktop')) 'OBS - Shorts Vertical.lnk'
  $s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)
  $s.TargetPath = $ObsExe
  $s.WorkingDirectory = Split-Path $ObsExe
  $s.Arguments = '--profile "Shorts Vertical" --collection "Shorts Vertical" --disable-shutdown-check'
  $s.Save()
  Write-Host "Atalho criado: $lnk"
}

Write-Host ''
Write-Host 'Perfil e cenas "Shorts Vertical" instalados:' -ForegroundColor Green
Get-ChildItem $prof | Select-Object -ExpandProperty FullName
Join-Path $scn 'ShortsVertical.json'
Write-Host "Gravacoes em: $PastaGravacao"
Write-Host 'Na primeira vez, confira em Configuracoes > Saida > Gravacao: HEVC NVENC, CQP 16, preset P7.' -ForegroundColor Yellow
