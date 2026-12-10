# Copia o perfil e as cenas do Chaos Racing para a configuracao real do OBS
$ErrorActionPreference = 'Stop'
$src  = $PSScriptRoot
$obs  = Join-Path $env:APPDATA 'obs-studio'
$prof = Join-Path $obs 'basic\profiles\ChaosRacing'
$scn  = Join-Path $obs 'basic\scenes'

if (Get-Process obs64 -ErrorAction SilentlyContinue) { Write-Host 'Feche o OBS antes de rodar este script.' -ForegroundColor Red; exit 1 }

New-Item -ItemType Directory -Force $prof, $scn | Out-Null
Copy-Item (Join-Path $src 'Perfil - Chaos Racing Gameplay\basic.ini') (Join-Path $prof 'basic.ini') -Force
Copy-Item (Join-Path $src 'Cenas - Chaos Racing.json') (Join-Path $scn 'ChaosRacing.json') -Force

# Define perfil/cenas ativos e pula o assistente de primeiro uso (OBS 31+ usa user.ini; global.ini por compatibilidade)
$ini = @"
[General]
FirstRun=true

[Basic]
Profile=Chaos Racing Gameplay
ProfileDir=ChaosRacing
SceneCollection=Chaos Racing
SceneCollectionFile=ChaosRacing
"@
foreach ($f in 'user.ini','global.ini') {
  $p = Join-Path $obs $f
  if (-not (Test-Path $p)) { Set-Content -Path $p -Value $ini -Encoding UTF8 }
  else { Write-Host "$f ja existia; mantido (use o menu Perfil/Colecao de cenas do OBS)." -ForegroundColor Yellow }
}

# Atalho na area de trabalho: abre o OBS ja com o replay buffer ligado
$exe = 'C:\Program Files\obs-studio\bin\64bit\obs64.exe'
$lnk = Join-Path ([Environment]::GetFolderPath('Desktop')) 'OBS - Chaos Racing.lnk'
$w = New-Object -ComObject WScript.Shell
$s = $w.CreateShortcut($lnk)
$s.TargetPath = $exe
$s.WorkingDirectory = Split-Path $exe
$s.Arguments = '--profile "Chaos Racing Gameplay" --collection "Chaos Racing" --startreplaybuffer --disable-shutdown-check'
$s.Save()

Write-Host ''
Write-Host 'OBS configurado:' -ForegroundColor Green
Get-ChildItem $prof, $scn | Select-Object FullName | Format-Table -HideTableHeaders
Write-Host "Atalho criado: $lnk"
