# Montagem e mixagem com FFmpeg

Como a gravação vira o short final: recorte em pé, efeitos de tela, legendas, som e volume. Tudo é feito por script, com
Python e FFmpeg, sem editor manual. O DaVinci Resolve (grátis) fica só para ajustes de olho, se precisar.

As receitas abaixo foram usadas e conferidas nos anúncios dos jogos, em dezembro de 2026. O script que junta tudo para os
shorts (`montagem/montar_short.py`) **ainda não existe**: veja [05-camera-efeitos-e-gravacao.md](05-camera-efeitos-e-gravacao.md),
seção 8.

---

## 1. A ordem

1. `montagem/conferir_gravacao.py <gravacao.mp4> --json tomada.json`: acha a claquete (o tempo zero), mede o recorte 9:16 e
   aponta trancos ([05-camera-efeitos-e-gravacao.md](05-camera-efeitos-e-gravacao.md), seção 3).
2. Recortar e reduzir até 1080×1920 com o filtro que o `.json` traz (`crop=...,scale=1080:1920:flags=lanczos`).
3. Pôr os efeitos de tela, o título fixo e as legendas.
4. Pôr o som: cada evento do episódio no seu tempo ([04-sonoplastia-e-animacao.md](04-sonoplastia-e-animacao.md), seção 4).
5. Ajustar o volume final para -14 LUFS e gerar o arquivo final.
6. Conferir sem assistir: folha de miniaturas e medição do volume.

---

## 2. Receitas de imagem

**Recorte da claquete e redução:**
```
-ss <tempo_zero> -i gravacao.mp4 -vf "crop=W:H:X:Y,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4"
```

**Aproximação lenta (5 % a 10 % durante o plano):**
`scale=w='trunc(1080*(1+0.08*t/DUR)/2)*2':h=-2:eval=frame,crop=1080:1920`

**Texto com fade e deslize:**
`drawtext=fontfile=titulo.ttf:textfile=x.txt:...:alpha='min(min((t-A)/0.18\,1)\,max((B-t)/0.18\,0))':enable='between(t\,A\,B)'`
- Use `textfile`, que aceita acentos e símbolos sem problema.
- Grave o arquivo de texto com `newline="\n"`: com CRLF o espaço entre as linhas dobra.
- Vírgulas dentro de expressões precisam de `\,`.

**Clarão (branco ou colorido) de 6 quadros:**
`color=c=white:s=1080x1920:d=0.1[f];[v][f]overlay=enable='between(t\,A\,A+0.1)'`
No máximo 3 clarões por segundo, por segurança das crianças.

**Arquivo final:** `libx264 -preset slow -crf 16 -pix_fmt yuv420p -r 60`, `aac 256k`, `-movflags +faststart`.

---

## 3. Mixagem

- **Camadas e volumes:** [04-sonoplastia-e-animacao.md](04-sonoplastia-e-animacao.md), seção 3.
- **A música abaixa sozinha quando alguém fala (ducking):** `[musica][bipes]sidechaincompress=threshold=0.008:ratio=20`, e
  depois `amix`.
- **Volume final:** `loudnorm=I=-14:TP=-1.5:LRA=11`, o padrão do TikTok e do YouTube. Os anúncios mediram -13,8 e -13,7.
- **Conferir:** `ffmpeg -i video.mp4 -af ebur128=framelog=quiet -f null -`. O resultado deve ficar entre -15 e -13 LUFS.
- **Música da moda do TikTok:** só pelo app, na hora de postar, e baixinha.

---

## 4. Conferir sem assistir

**Folha de miniaturas (um quadro por segundo, com o segundo escrito):**
```
ffmpeg -i video.mp4 -vf "fps=1,scale=240:-2,drawtext=fontfile=f.ttf:text='%{eif\:t\:d}':fontsize=24:fontcolor=yellow:x=4:y=4,tile=10x8" -frames:v 1 folha.png
```

**Separar falas de um áudio único:** use o `silencedetect` e corte nas pausas mais longas, **na ordem em que aparecem**.
Ordenar por duração dá o erro "-to menor que -ss".

---

## 5. Onde fica o FFmpeg

`winget install Gyan.FFmpeg` instala em
`%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\...\bin`. Os scripts procuram
o FFmpeg primeiro no `PATH` e depois nessa pasta.
