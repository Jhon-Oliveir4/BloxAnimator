# Fecha o OBS, aplica as cenas e a pasta de gravacao deste kit e abre o OBS de novo pelo atalho.
# Pasta de gravacao: a linha FilePath de "Perfil - Chaos Racing Gameplay\basic.ini".
$ErrorActionPreference = 'Stop'
$obs = Get-Process obs64 -ErrorAction SilentlyContinue
if ($obs) { $obs.CloseMainWindow() | Out-Null; Start-Sleep 4; if (-not $obs.HasExited) { Stop-Process -Id $obs.Id -Force } }
Start-Sleep 1
$cfg = Join-Path $env:APPDATA 'obs-studio\basic'

$dest = Join-Path $cfg 'scenes\ChaosRacing.json'
Copy-Item (Join-Path $PSScriptRoot 'Cenas - Chaos Racing.json') $dest -Force
Write-Host "Cenas atualizadas: $dest" -ForegroundColor Green

# So troca a pasta de gravacao no perfil real; o resto do que o OBS salvou fica como esta.
$want = (Select-String (Join-Path $PSScriptRoot 'Perfil - Chaos Racing Gameplay\basic.ini') -Pattern '^FilePath=(.+)$').Matches[0].Groups[1].Value
New-Item -ItemType Directory -Force $want | Out-Null
$ini = Join-Path $cfg 'profiles\ChaosRacing\basic.ini'
$lines = Get-Content $ini -Encoding UTF8
$lines = $lines | ForEach-Object { if ($_ -match '^FilePath=') { 'FilePath=' + $want.Replace('\', '\\') } else { $_ } }
[IO.File]::WriteAllLines($ini, $lines, (New-Object Text.UTF8Encoding $false))
Write-Host "OBS grava em: $want" -ForegroundColor Green

Start-Process (Join-Path ([Environment]::GetFolderPath('Desktop')) 'OBS - Chaos Racing.lnk')
