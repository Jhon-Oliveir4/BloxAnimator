# Anúncios e trailers de jogos Roblox

Kit para produzir anúncios curtos (TikTok, Reels, Shorts) e trailers dos jogos Roblox, quase tudo automático:
gravar no Roblox Studio com o OBS, montar com Python + FFmpeg, vozes neurais grátis e trilha original gerada por código.

Os vídeos (gravações e exportados) **não** ficam no repositório: ficam em `Vídeos\Anuncios\<jogo>\`.

## Comece por aqui

| Documento | Para quê |
|---|---|
| [docs/01-fluxo-de-producao.md](docs/01-fluxo-de-producao.md) | Passo a passo de um vídeo novo, do zero ao arquivo final |
| [docs/02-gravacao-no-studio.md](docs/02-gravacao-no-studio.md) | Câmera de trailer, teclas do jogo, OBS, como gravar sem bagunçar a tela |
| [docs/03-montagem-ffmpeg.md](docs/03-montagem-ffmpeg.md) | Como os scripts montam o vídeo e receitas de FFmpeg que funcionaram |
| [docs/04-audio-vozes-trilha.md](docs/04-audio-vozes-trilha.md) | Vozes grátis, trilha original, mixagem e volume |
| [docs/05-historico-fastfood.md](docs/05-historico-fastfood.md) | Cada versão feita, o que deu errado e o que foi aprovado |
| [docs/06-mapa-das-gravacoes.md](docs/06-mapa-das-gravacoes.md) | Em que segundo de cada gravação está cada cena boa |
| [docs/07-direitos-e-cuidados.md](docs/07-direitos-e-cuidados.md) | Música, vozes, nome do jogo: o que pode e o que não pode |
| [docs/08-shorts-de-animacao.md](docs/08-shorts-de-animacao.md) | Shorts de animação (estilo @YourNoobDude, @Mashles27, @StreenMann, @v1tin): pesquisa, formato, roteiro e procedimento |
| [docs/09-elenco.md](docs/09-elenco.md) | A Família Tuti: personagens, peças-assinatura, rostos e vozes em bipes |
| [docs/10-roteiros.md](docs/10-roteiros.md) | Decupagem das referências, de onde vêm as ideias, modelo de roteiro e 3 episódios de 1 minuto prontos |
| [docs/11-sonoplastia-e-animacao.md](docs/11-sonoplastia-e-animacao.md) | Direitos do som, biblioteca de efeitos, volumes, tempo de cada som, voz em bipes que não cansa, animação de verdade e repositórios do GitHub |
| [docs/12-camera-efeitos-e-gravacao-vertical.md](docs/12-camera-efeitos-e-gravacao-vertical.md) | Gravação em pé sem perder qualidade, área segura, planos, movimentos e tremores de câmera, efeitos visuais |
| [Shorts/](Shorts) | Ferramentas dos shorts: `studio/Claquete.luau` e `scripts/conferir_gravacao.py` (recorte 9:16, tempo zero, trancos) |
| [_Config-OBS/instalar-shorts-vertical.ps1](_Config-OBS/instalar-shorts-vertical.ps1) | Perfil e cenas do OBS para gravar em pé, 2160×3840 |
| [TASKS.md](TASKS.md) | Registro do trabalho: pedidos, o que foi feito, verificado e pendente |
| [LEIA-ME.md](LEIA-ME.md) | Mapa das pastas no PC |

## Pastas

```
README.md                 este arquivo
LEIA-ME.md                mapa das pastas no PC
docs\                     guias e histórico
_Config-OBS\              cenas e perfil do OBS + scripts para instalar
_Config-DaVinci\          projeto 9x16 e fontes no DaVinci Resolve
Chaos-Racing\             guia de vídeos do Chaos Racing
FASTFOOD\
  roteiro-v2.md           roteiro dos anúncios verticais
  scripts\                montar_v2/v3 (9:16), montar_trailer (16:9), gerar_vozes, compor_trilha
  audio\                  vozes geradas e efeitos (a trilha .wav é gerada pelo script)
  v1-davinci\             montagem antiga do vídeo 1 no DaVinci
```

## Resultado aprovado (dezembro de 2026)

| Vídeo | Formato | Script |
|---|---|---|
| Anúncio 3 (tour do lobby + gameplay, voz Antonio) | 1080x1920, 60 fps, 31 s | `FASTFOOD/scripts/montar_v3.py` |
| Trailer com textos | 1920x1080, 60 fps, 48 s | `montar_trailer.py` |
| Trailer sem textos (site do jogo) | 1920x1080, 60 fps, 48 s | `montar_trailer.py --sem-texto` |
