# Gera a narracao do anuncio FASTFOOD com a voz Maria (pt-BR) do Windows.
# Uma fala por tomada, em WAV, na pasta "narracao" ao lado deste script.
Add-Type -AssemblyName System.Speech
$out = Join-Path $PSScriptRoot '..\audio\narracao-v1-maria'
New-Item -ItemType Directory -Force $out | Out-Null

$falas = [ordered]@{
  '01' = 'Já viu uma pizza cair de paraquedas?'
  '02' = 'Bem-vindo à Rua dos Sabores!'
  '03' = 'Solte o prato lá de cima...'
  '04' = 'e acerte a mesa antes dos outros chefs!'
  '05' = 'Paraquedas na hora certa? Estrelas pra você!'
  '06' = 'Míssil, escudo... vale tudo!'
  '07' = 'Ganhe XP, suba de nível e libere visuais novos.'
  '08' = 'Será que você vira o melhor chef? Chama os amigos e joga FASTFOOD no Roblox!'
}

foreach ($k in $falas.Keys) {
  $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
  $s.SelectVoice('Microsoft Maria Desktop')
  $ssml = @"
<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="pt-BR">
  <prosody rate="+15%" pitch="+12%" volume="100">$($falas[$k])</prosody>
</speak>
"@
  $file = Join-Path $out "fala$k.wav"
  $s.SetOutputToWaveFile($file)
  $s.SpeakSsml($ssml)
  $s.Dispose()
  Write-Host "ok $file"
}
