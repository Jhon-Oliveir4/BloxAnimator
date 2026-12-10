# Anúncios de jogos: mapa das pastas

## Onde fica cada coisa

```
Documentos\Anuncios-Jogos\
  LEIA-ME.md               este guia
  _Config-OBS\             cenas e perfil do OBS (servem para todos os jogos)
  _Config-DaVinci\         script de projeto 9x16 e fontes do DaVinci
  Chaos-Racing\            guia de vídeos do Chaos Racing
  FASTFOOD\
    scripts\               geram narração e efeitos sonoros e montam o vídeo
    audio\narracao-v1-maria\   vozes do vídeo 1 (voz do Windows, aposentada)
    audio\narracao-v3-antonio\ vozes do anúncio 3 (edge-tts, aprovadas)
    audio\sfx\             efeitos (whoosh, pop)
    audio\musica\          músicas livres de direitos (anote a licença ao lado)
    v1-davinci\            montagem antiga do vídeo 1 no DaVinci

Vídeos\Anuncios\
  FASTFOOD\Gravacoes\      o OBS grava aqui (descartadas\ = tomadas ruins)
  FASTFOOD\Exportados\     vídeos prontos (FASTFOOD_v1_9x16.mp4, v2...)
  Chaos-Racing\Gravacoes\ e Exportados\
```

## Como sai um anúncio (sem girar a tela)

1. **Gravar em paisagem, normal.** OBS, cena "Roblox Studio (jogo)", com o jogo em tela cheia no Studio.
   No Studio, a câmera de trailer usa as teclas 9 e 8 (tomadas), 7 (esconde a interface) e 0 (desliga).
2. **Montar na vertical (9:16)** como os canais de gameplay fazem:
   - o jogo inteiro no meio, sem corte;
   - o fundo é o mesmo vídeo ampliado e desfocado;
   - texto grande em cima, legenda embaixo;
   - nos closes das tomadas de cinema, um recorte vertical do assunto.
3. **Som:** a narração fica na frente e o som do jogo abaixa sozinho quando alguém fala (ducking), com volume final em -14 LUFS, o padrão do TikTok.
4. **Exportar** em 1080x1920, 60 fps, para `Vídeos\Anuncios\<jogo>\Exportados`.

## Ferramentas instaladas

| Ferramenta | Uso |
|---|---|
| OBS | gravação |
| DaVinci Resolve | edição manual |
| FFmpeg 9.1 | montagem e mixagem automática |
| Python 3.12 | scripts e vozes neurais |
| edge-tts | vozes neurais grátis (gerar_vozes.py) |
| CapCut | edição manual (a voz dele pede login) |

Guias completos: veja `README.md` e a pasta `docs\`.
