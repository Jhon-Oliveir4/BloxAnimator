# BloxAnimator

**Padrão visual de todas as novas produções** — [TREINO-v1 · Quem treinou quem?](docs/13-identidade.md)

![Referência de atuação, iluminação e composição](docs/treino-v1.jpg)

Consulte a [política de produção e o radar de tendências](docs/12-fabrica.md). Execute `python montagem/produzir.py metricas` para atualizar a pauta e a agenda locais.

Esta versão deriva de [GabrielCaSantana/BloxAnimator](https://github.com/GabrielCaSantana/BloxAnimator) e acrescenta a renderização vertical local de BANANA_PT em 1080 × 1920 a 60 fps.

## Renderização vertical no Windows

1. Instale as dependências com `python -m pip install -r montagem/requirements-vertical.txt`.
2. Consulte o [guia de captura e áudio](docs/10-render-vertical-local.md) para preparar o projeto do Studio e a mixagem. Os arquivos de mídia, o projeto local do Studio e o cache de captura ficam fora do Git.
3. Execute `.\render-banana.ps1` na raiz do projeto. Veja também as [medições de desempenho](docs/11-desempenho-banana.md).

Para testar a montagem, execute `python -m unittest discover -s montagem/testes`.

## Fluxo de produção

Produção de **animações curtas em Roblox** para TikTok, Instagram Reels e YouTube Shorts. O público é **geral: adolescentes e adultos**, o público atual do Roblox,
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
| [docs/02-elenco.md](docs/02-elenco.md) | A Família Blitz: personagens, peças-assinatura, rostos e vozes em bipes |
| [docs/03-roteiros.md](docs/03-roteiros.md) | Decupagem das referências, de onde vêm as ideias, modelo de roteiro e 3 episódios de 1 minuto prontos |
| [docs/04-sonoplastia-e-animacao.md](docs/04-sonoplastia-e-animacao.md) | Direitos do som, biblioteca de efeitos, volumes, tempo de cada som, voz que não cansa, animação de verdade |
| [docs/05-camera-efeitos-e-gravacao.md](docs/05-camera-efeitos-e-gravacao.md) | Gravação em pé em 4K sem virar o monitor, área segura, planos, movimentos, tremores e efeitos visuais |
| [docs/06-montagem-e-mixagem.md](docs/06-montagem-e-mixagem.md) | Receitas de FFmpeg para o recorte, os textos, o clarão, a mixagem e o volume final |
| [docs/07-mapa-de-animacao.md](docs/07-mapa-de-animacao.md) | O mapa de gravação no Studio: cenários, objetos 3D da loja, marcas de câmera e de ator, luz e climas |
| [docs/08-fluxo-gravacao-e-edicao.md](docs/08-fluxo-gravacao-e-edicao.md) | **O fluxo de produção:** um roteiro, um relógio, uma tomada; as 7 travas contra som atrasado; padrão visual único; conferências automáticas; gravação pelo MCP do Studio |
| [docs/09-instalacao-pc-de-gravacao.md](docs/09-instalacao-pc-de-gravacao.md) | O que instalar e configurar no computador de gravação: MCP do Studio, OBS, bibliotecas e plugins de animação |
| [docs/10-metricas-agenda-e-publicacao.md](docs/10-metricas-agenda-e-publicacao.md) | Métricas (leads, CTR, gancho, retenção), relatório de melhorias e tendências, análise das referências, agenda de envios e publicação |
| [TASKS.md](TASKS.md) | Registro do trabalho: pedidos, o que foi feito, verificado e pendente |

## Pastas

```
README.md                    este arquivo
CLAUDE.md                    regras para o Claude (inclusive no MCP do Studio)
TASKS.md                     registro do trabalho (o mais recente no topo)
docs\                        guias, na ordem do fluxo
studio\                      código Luau para o Roblox Studio
  ConstruirMapa.luau         monta o mapa de animação (cenários, objetos 3D da loja, marcas, luz e climas)
  Claquete.luau              quadro branco no começo e no fim de cada tomada (tempo zero e recorte)
  Diretor.luau               diretor de cena: toca o episódio pelo relógio (câmera, poses R6, rostos, tremores)
  RodarEpisodio.server.luau  roda o episódio do atributo BloxEpisodio quando o Studio entra em Run
animacoes\                   biblioteca de animação por dados
  biblioteca.json            poses e ações R6 (com as marcas de passo e impacto)
  elenco.json                voz em bipes e ritmo de passos de cada personagem
episodios\                   roteiros (EP000 = teste de sincronia, DEMO = exemplo de todos os recursos)
sons\                        biblioteca de sons (só no computador de gravação; veja sons\LEIA.md)
obs\                         OBS para gravar em pé
  instalar-shorts-vertical.ps1   instala o perfil e as cenas "Shorts Vertical"
montagem\                    scripts Python + FFmpeg
  conferir_gravacao.py       confere a gravação: claquete, recorte 9:16, nitidez e trancos
  produzir.py                um comando por etapa: sons, compilar, gravar, montar, tudo, metricas, agenda, publicado
  compilar_episodio.py       roteiro -> tempos exatos para o Studio e para a montagem (+ bipes.py, as vozes)
  montar_short.py            vídeo final + corte curto + conferências (estilo.json = padrão visual)
  gerar_sons.py              gera a biblioteca de sons por síntese (nada baixado)
  preparar_sons.py           mede o ataque de cada som da biblioteca
  obs_controle.py            liga e desliga a gravação do OBS
  testes\                    36 testes (python -m unittest discover -s montagem/testes)
metricas\                    análise das métricas, referências e agenda de envios (guia 10)
  plano.json                 demanda, horários, testes e metas
  referencias.json           dados públicos dos 4 canais de referência
  publicados.json            registro do que foi publicado (criado no primeiro envio)
  entrada\                   planilhas exportadas das plataformas (fora do git)
envios\                      uma pasta por envio agendado (fora do git)
saida\                       o que o compilador e a montagem geram (fora do git)
```

## Situação (14/12/2026)

- **Prontos:**
  - os guias;
  - o perfil do OBS;
  - o construtor do mapa;
  - a produção inteira (guia 08, seção 8): compilador, vozes, diretor de cena, biblioteca de animação R6, montagem,
    conferências e controle do OBS;
  - a biblioteca de sons, gerada por script (`sons/LEIA.md`);
  - o módulo de métricas, referências e agenda de envios (guia 10).
- **Ainda não testados no Studio nem no PC de gravação:** o mapa, o diretor, a montagem com FFmpeg, o OBS e a tela virtual.
- **A fazer:**
  - instalar o computador de gravação (guia 09);
  - gravar o EP000 (teste de sincronia) e o DEMO (confere os eixos das poses);
  - o elenco R6 vestido, com os rostos e as roupas da loja;
  - o piloto de 15 s do EP001.
