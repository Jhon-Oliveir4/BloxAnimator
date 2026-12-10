# Montagem com FFmpeg

## Scripts

| Script | Saída | Como monta |
|---|---|---|
| `montar_v2.py` | base comum | caminhos (`FFMPEG`, `FONTS`, `KIT`, `OUT_DIR`), `duracao()`, `dividir_em_falas()` (corta um áudio único nas pausas mais longas), `achar_falas()` |
| `montar_v3.py` | 1080x1920, 60 fps | `TOMADAS` = (arquivo, início, fim, título, nº da fala, transição). Jogo no meio, fundo desfocado, título com "pop", legenda da fala, xfade entre tomadas |
| `montar_trailer.py` | 1920x1080, 60 fps | `TOMADAS` = (arquivo, segundo que cai na batida, duração, transição). Cortes na batida da trilha (120 BPM, compassos de 2 s), cartelas em `TEXTOS`; `--sem-texto` tira tudo |

## Regras que evitaram erro

- **A voz manda no tempo**: se a fala é mais longa que a tomada, o script estica a última tomada do grupo (voz + 0,55 s). A próxima fala só começa 0,12 s depois da anterior terminar.
- As gravações do OBS têm faixas pretas: recorte `crop=1920:1000:0:40` (o `cropdetect` deu 1920:1002:0:38).
- Para tirar os botões do Roblox no 16:9: `crop=1672:940:240:44` e escala para 1920x1080.
- Transições do trailer **centradas na batida**: cada tomada começa meia transição antes e termina meia depois.
- Zoom lento alternado (aproxima/afasta, 6 a 7%) dá ar de cinema sem tremer.

## Receitas

**Vertical com fundo desfocado** (ideia):
```
[0:v]crop=1920:1000:0:40,split[a][b];
[a]scale=-2:1920,crop=1080:1920,boxblur=30[bg];
[b]crop=1440:1000:240:0,scale=1080:-2[fg];
[bg][fg]overlay=0:540
```

**Zoom lento (Ken Burns)**: `scale=w='trunc(1920*(1+0.06*t/DUR)/2)*2':h=-2:eval=frame,crop=1920:1080`

**Texto com fade e deslize**: `drawtext=fontfile=title.ttf:textfile=x.txt:...:alpha='min(min((t-A)/0.18\,1)\,max((B-t)/0.18\,0))':enable='between(t\,A\,B)'`
- Use `textfile` (acentos e símbolos sem dor de cabeça) e grave com `newline="\n"`: com CRLF o espaço entre linhas dobra.
- Vírgulas dentro de expressões precisam de `\,`.

**Ducking (jogo abaixa quando a voz fala)**: `[jogo][voz]sidechaincompress=threshold=0.008:ratio=20` e depois `amix`.

**Volume final**: `loudnorm=I=-14:TP=-1.5:LRA=11`. Conferir: `ffmpeg -i video.mp4 -af ebur128=framelog=quiet -f null -`.

**Folha de miniaturas (ver o vídeo sem assistir)**:
```
ffmpeg -ss 28 -i gravacao.mp4 -t 104 -vf "fps=1,scale=240:-2,drawtext=fontfile=f.ttf:text='%{eif\:t+28\:d}':fontsize=24:fontcolor=yellow:x=4:y=4,tile=13x8" -frames:v 1 folha.png
```

**Separar falas de um áudio único**: `silencedetect` e cortar nas pausas mais longas, **em ordem de posição** (ordenar por duração dá "-to menor que -ss").

**Encode final**: `libx264 -preset slow -crf 16/17 -pix_fmt yuv420p -r 60`, `aac 256k`, `-movflags +faststart`.
