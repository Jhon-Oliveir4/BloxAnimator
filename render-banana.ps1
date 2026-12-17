param([int[]]$Plano=@(), [string]$Versao="1")
$ErrorActionPreference="Stop"
Push-Location $PSScriptRoot
try {
    $studio = @(Get-Process RobloxStudioBeta -ErrorAction SilentlyContinue | Where-Object {
        $_.MainWindowTitle -match '(BANANA_PT_Studio|BANANA_PT|BananaTeste)\.rbxlx'
    })
    if ($studio.Count -gt 1) { throw "Deixe só uma janela BANANA_PT ou BananaTeste aberta." }
    $janela = if ($studio.Count) { $studio[0].MainWindowHandle } else { 0 }
    $opcoes = @()
    foreach ($i in $Plano) { $opcoes += @("--plano",$i) }
    python montagem/produzir.py vertical --cena saida/BANANA_PT/cena.json --audio saida/BANANA_PT/audio_pt.wav --saida saida/BANANA_PT/BANANA_PT_1080p60.mp4 --hwnd $janela --alinhar --versao $Versao @opcoes
    if ($LASTEXITCODE -ne 0) {throw "Renderização incompleta. Confira o log e execute novamente."}
} finally { Pop-Location }


