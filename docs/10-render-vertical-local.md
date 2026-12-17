# BANANA_PT em 1080 × 1920 a 60 FPS

O perfil local usa o ensaio 3D de BANANA_PT com 1.267 amostras de 55 peças. A câmera, as poses e os rostos são avaliados na linha do tempo de 60 Hz. A câmera gira 90 graus no Studio e o FFmpeg desfaz a rotação. O vídeo não recebe ampliação ou interpolação óptica.

## Reexportar ou trocar o som

Na raiz do BloxAnimator, execute no PowerShell:

```powershell
.\render-banana.ps1
```

O resultado fica em `saida/BANANA_PT/BANANA_PT_1080p60.mp4`. Com o cache completo, o Studio pode ficar fechado. Para atualizar o áudio, substitua `saida/BANANA_PT/audio_pt.wav` por uma mixagem de 20 segundos. A faixa de vídeo é copiada sem recodificação. A voz em português pertence ao MP4 e foi sintetizada localmente. O Play do Studio continua sem essa mixagem.

## Refazer imagens

Use o arquivo BANANA_PT_Studio.rbxlx em modo de edição. O perfil foi calibrado para esta máquina em 1920 × 1080, escala de 100%, com o Explorer à direita. Salve o trabalho aberto antes de iniciar. Mantenha a janela disponível durante a captura. A restauração de posição é automática na saída normal do Python.

1. Abra o projeto no Studio. Deixe a barra de comandos acessível.
2. Para refazer só o último plano, execute `.\render-banana.ps1 -Plano 7`. A numeração vai de 1 a 7. Para invalidar todo o cache após trocar o cenário ou elenco, use `.\render-banana.ps1 -Versao 2` e mantenha essa versão nas próximas chamadas.
3. Se houver quadros pendentes, enquanto o servidor aguarda, execute na barra de comandos do Studio ou via MCP:

```lua
require(game.ServerStorage.BloxAnimator.IniciarVertical:Clone())()
```

O módulo restaura o acesso HTTP ao valor anterior. O servidor só aceita conexões no próprio computador, pela porta 8767. A câmera deve informar exatamente 1920 × 1080. O alinhamento automatizado usa a geometria desta máquina. Se o layout do Studio mudar, confira a posição antes de reaproveitar o perfil.

Após interrupção, execute novamente o comando e a chamada do Studio. Arquivos incompletos ficam fora do cache válido. Caso a interrupção tenha ocorrido durante a substituição de um plano previamente completo, repita o parâmetro -Plano. Para evitar que o servidor aguarde indefinidamente, há um limite de quatro minutos sem requisição. Cada versão completa usa cerca de 7,5 GB para quadros BGR, além do vídeo comprimido. O cache fica em `saida/cache60`.

## Dependências e escopo

Windows, Python 3.12, FFmpeg e FFprobe no PATH. Dependências Python em `montagem/requirements-vertical.txt`. O codificador testa o NVENC antes de iniciar e recorre a libx264 se ele falhar no teste. As amostras e a mixagem locais estão em `saida/BANANA_PT`, fora do Git. O perfil foi testado para o roteiro e a câmera de BANANA_PT. Um roteiro com outras ações requer um novo ensaio de poses e revisão dos cortes. Preserve os arquivos do projeto juntamente com a pasta de saída para reutilizar as amostras.

O comando `python montagem/produzir.py vertical --help` mostra os parâmetros avançados. As verificações incluem tamanho de quadro, congelamento, contagem, duração, resolução, taxa de quadros e hashes de imagens decodificadas. Elas não detectam todos os erros visuais.
