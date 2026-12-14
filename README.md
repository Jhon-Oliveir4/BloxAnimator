# BloxAnimator

Produção de **animações curtas em Roblox** para TikTok, Instagram Reels e YouTube Shorts. O público é de **10 a 14 anos**,
no estilo de @YourNoobDude, @Mashles27, @StreenMann e @v1tin. As mesmas ferramentas servem para vídeo de propaganda,
mas esse não é o foco.

**O fluxo:**
1. A animação, a câmera e os efeitos são feitos por scripts **Luau** no **Roblox Studio**.
2. O **OBS** grava em pé, num monitor virtual em 4K.
3. A montagem e todo o som são feitos por **Python e FFmpeg**.

Nada de dublagem: os personagens falam em **bipes melódicos**, então o vídeo funciona em qualquer país.

Os vídeos (gravações e exportados) **não** ficam no repositório: ficam em `Vídeos\Shorts\`.

## Guias

| Documento | Para quê |
|---|---|
| [docs/01-referencias-e-formato.md](docs/01-referencias-e-formato.md) | Os 4 canais de referência, formatos e durações, regras das plataformas, procedimento de cada vídeo, público de 10 a 14 anos |
| [docs/02-elenco.md](docs/02-elenco.md) | A Família Tuti: personagens, peças-assinatura, rostos e vozes em bipes |
| [docs/03-roteiros.md](docs/03-roteiros.md) | Decupagem das referências, de onde vêm as ideias, modelo de roteiro e 3 episódios de 1 minuto prontos |
| [docs/04-sonoplastia-e-animacao.md](docs/04-sonoplastia-e-animacao.md) | Direitos do som, biblioteca de efeitos, volumes, tempo de cada som, voz que não cansa, animação de verdade |
| [docs/05-camera-efeitos-e-gravacao.md](docs/05-camera-efeitos-e-gravacao.md) | Gravação em pé em 4K sem virar o monitor, área segura, planos, movimentos, tremores e efeitos visuais |
| [docs/06-montagem-e-mixagem.md](docs/06-montagem-e-mixagem.md) | Receitas de FFmpeg para o recorte, os textos, o clarão, a mixagem e o volume final |
| [docs/07-mapa-de-animacao.md](docs/07-mapa-de-animacao.md) | O mapa de gravação no Studio: cenários, objetos 3D da loja, marcas de câmera e de ator, luz e climas |
| [TASKS.md](TASKS.md) | Registro do trabalho: pedidos, o que foi feito, verificado e pendente |

## Pastas

```
README.md                    este arquivo
TASKS.md                     registro do trabalho (o mais recente no topo)
docs\                        guias, na ordem do fluxo
studio\                      código Luau para o Roblox Studio
  ConstruirMapa.luau         monta o mapa de animação (cenários, objetos 3D da loja, marcas, luz e climas)
  Claquete.luau              quadro branco no começo de cada tomada (tempo zero e recorte)
obs\                         OBS para gravar em pé
  instalar-shorts-vertical.ps1   instala o perfil e as cenas "Shorts Vertical"
montagem\                    scripts Python + FFmpeg
  conferir_gravacao.py       confere a gravação: claquete, recorte 9:16, nitidez e trancos
```

## Situação (14/12/2026)

- **Prontos:** os guias de referência, elenco, roteiros, som, câmera e montagem; o perfil do OBS; a claquete; a conferência
  da gravação; o construtor do mapa.
- **Ainda não testados no Studio nem no PC de gravação:** o mapa, a claquete, o OBS e a tela virtual.
- **A fazer:**
  - o diretor de cena, que lê o roteiro e anima;
  - a câmera vertical;
  - a biblioteca de efeitos;
  - o `montar_short.py`;
  - os rostos e as roupas da loja;
  - o piloto de 15 s do EP001.
