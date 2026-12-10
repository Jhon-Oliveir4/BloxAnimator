# Áudio: vozes, trilha e mixagem

## Vozes (grátis, sem login)

`gerar_vozes.py` usa o **edge-tts** (vozes neurais da Microsoft):

| Voz | Resultado |
|---|---|
| `pt-BR-AntonioNeural` | **escolhida** para o anúncio 3: animada, clara |
| `pt-BR-FranciscaNeural` | feminina, boa alternativa |
| `pt-BR-ThalitaMultilingualNeural` | feminina, mais jovem |

Ajustes: `rate=+12%` (ritmo de TikTok), `pitch=+2Hz`; reticências viram vírgula para a fala não arrastar.

O que **não** funcionou:
- voz do Windows (SAPI, "Maria", vídeo 1): robótica, reprovada;
- "Texto em fala" do CapCut: pede login (TikTok/Google/Facebook);
- o TikTok Studio põe voz no app, mas não exporta para montar fora.

## Trilha original do trailer

`compor_trilha.py` **compõe** a música por código (sem direitos de terceiros): 120 BPM, Dó maior (C–G–Am–F), 48 s.

| Compassos | Tempo | Parte |
|---|---|---|
| 0–1 | 0–4 s | intro: acordes e chimbal |
| 2–8 | 4–18 s | verso: bumbo, baixo, arpejo |
| 9 | 18–20 s | subida: caixa acelerando e ruído |
| 10–19 | 20–40 s | drop: bumbo em todo tempo, caixa, melodia |
| 20–23 | 40–48 s | final e acorde que se apaga |

Os cortes do trailer caem nessas batidas (múltiplos de 2 s, flash no drop aos 20 s). Para mudar o clima, mude `CHORDS`, `MELODY` e `BPM`; se mudar o BPM, mude também as durações em `TOMADAS`.

## Mixagem

- Anúncios: voz ×2,4, jogo a 0,30 com ducking, whoosh em cada transição, pop em cada título.
- Trailer: trilha + jogo a 0,35 + whoosh nas viradas.
- Final sempre `loudnorm` em **-14 LUFS** (TikTok, YouTube). Medido: anúncio 3 = -13,8; trailer = -13,7.
- Música da moda no TikTok: coloque pelo app, baixinha, na hora de postar.
