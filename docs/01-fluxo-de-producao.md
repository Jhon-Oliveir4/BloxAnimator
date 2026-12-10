# Fluxo de produção de um vídeo

## Ferramentas (instaladas no PC)

| Ferramenta | Onde | Uso |
|---|---|---|
| Roblox Studio | — | o jogo, com a câmera de trailer do repositório `rea-devtest` |
| OBS | cena **"Roblox Studio (jogo)"** | gravação em paisagem 1920x1080 |
| FFmpeg 9.1 | `winget install Gyan.FFmpeg` (fica em `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_...\bin`) | montagem e mixagem |
| Python 3.12 | `%LOCALAPPDATA%\Programs\Python\Python312\python.exe` | scripts |
| edge-tts | `python -m pip install --user edge-tts` | vozes neurais grátis |
| DaVinci Resolve / CapCut | — | edição manual, se quiser (opcional) |

## Passo a passo

1. **Roteiro.** Uma ideia por corte, nenhum corte com mais de 3 s nos anúncios. Público de 5 a 20 anos: rápido, engraçado, com chamada para jogar.
2. **Gravar** (detalhes em [02-gravacao-no-studio.md](02-gravacao-no-studio.md)):
   - Studio em Play, jogo grande na tela, OBS gravando em `Vídeos\Anuncios\<jogo>\Gravacoes`;
   - **não gire o monitor**: grava em paisagem e a montagem faz o vertical;
   - percorre as tomadas da câmera de trailer (tecla 9) e joga uma partida inteira.
3. **Anotar os tempos** das cenas boas. Uma folha de miniaturas ajuda muito (receita em [03-montagem-ffmpeg.md](03-montagem-ffmpeg.md)). Anote em [06-mapa-das-gravacoes.md](06-mapa-das-gravacoes.md).
4. **Ajustar o script**: copie o `montar_v3.py` (vertical) ou `montar_trailer.py` (16:9) e troque a lista `TOMADAS` (arquivo, segundo, duração, título, transição) e as `FALAS`.
5. **Vozes**: `python -P FASTFOOD\scripts\gerar_vozes.py` (edge-tts; veja [04-audio-vozes-trilha.md](04-audio-vozes-trilha.md)).
6. **Montar**: `python -I FASTFOOD\scripts\montar_v3.py` (ou `montar_trailer.py`). Sai em `Vídeos\Anuncios\FASTFOOD\Exportados`.
7. **Conferir sem assistir**: folha de miniaturas do vídeo final + volume (`ebur128`, alvo -14 LUFS).
8. **Publicar**: a música da moda o próprio TikTok coloca, baixinha, por cima.

## Comandos prontos (PowerShell)

```powershell
$py = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
cd "$HOME\Documents\Anuncios-Jogos\FASTFOOD\scripts"
& $py -P gerar_vozes.py                      # vozes do anúncio (pt-BR-AntonioNeural)
& $py -I montar_v3.py audio\narracao-v3-antonio   # anúncio vertical
& $py -I compor_trilha.py                    # trilha original do trailer (35 s para gerar)
& $py -I montar_trailer.py                   # trailer 16:9 com textos
& $py -I montar_trailer.py --sem-texto       # trailer 16:9 só gameplay
```

`-I` isola o Python (mais seguro); o `gerar_vozes.py` precisa de `-P` porque o `-I` ignora os pacotes instalados com `--user`.
