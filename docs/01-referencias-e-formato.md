# Shorts de animação Roblox: referências, formato e procedimento

> A duração das novas produções segue [a política editorial](12-fabrica.md). Os tempos de exemplos antigos são referências históricas.

Guia para produzir shorts de animação (YouTube Shorts, TikTok, Instagram Reels), sempre pelo mesmo fluxo:
**animação, câmera e bipes de voz em Luau no Roblox Studio → OBS → montagem por script (Python + FFmpeg)**.
Público: **geral, adolescentes e adultos** (o público atual do Roblox; decisão do dono em 14/12/2026). Estilo de referência: **@YourNoobDude**, **@Mashles27**, **@StreenMann** e **@v1tin**
(comparação na seção 1.1). Pesquisa feita em 14/12/2026.

---

## 1. O que a pesquisa mostrou

### O canal de referência: @YourNoobDude

| Dado | Valor (14/12/2026) |
|---|---|
| Começou | 23/05/2026 (menos de 7 meses) |
| Inscritos | 691 mil |
| Vídeos | 79 (média de **2 a 3 por semana**, não 4 por dia) |
| Duração | **15 a 24 s** (o mais visto, 41 milhões, tem 23 s) |
| Visualizações | quase todos entre 2 e 41 milhões; o 3º vídeo do canal já passou de 11 milhões |

**Como são os vídeos:**
- **Elenco fixo, uma família:** avô, avó, mãe, pai, irmão mais novo, irmã, filho e o pet. Quem assiste volta pela família,
  não pelo vídeo solto.
- **Situação do dia a dia que toda criança reconhece:** o pet fez sujeira, a família vê você com uma amiga, dia de neve,
  o avô reencontra um amigo, quem mais ajuda em casa.
- **Fórmula de título:** "Family reactions when…", "… be like", "When…", "POV: …", "… now vs before",
  "… friend circle". O título fica **escrito no topo do vídeo inteiro** (branco com contorno preto).
- **Estrutura:** uma cena mostra a situação, cada parente reage de um jeito, cada vez mais exagerado, e o final é a
  reação mais absurda (quase sempre do avô ou do pet).
- **Visual:** avatares de bloco clássicos, com o rosto trocado para mostrar a emoção, casa realista com luz quente,
  câmera perto do rosto e cortes a cada 1 ou 2 s.
- **Som:** sem fala, só música e efeitos. **Atenção:** o canal usa trilha de anime com direitos autorais (por exemplo,
  "You Say Run"). Nós **não** fazemos isso (veja a seção 7).

### 1.1 Os quatro canais lado a lado

| | @YourNoobDude | @Mashles27 | @StreenMann | @v1tin (Brasil) |
|---|---|---|---|---|
| Inscritos / vídeos | 691 mil / 79 | 3,15 mi / 74 | 1,09 mi / 240 | 1,2 mi / 432 |
| Ritmo recente | 2 a 3 por semana | 1 a 2 por semana | 1 por semana | quase 1 por dia |
| Duração | 15 a 24 s | 37 a 44 s | 6 a 40 s (a maioria 12 a 24 s) | **90 a 155 s** |
| Mais visto (amostra) | 41 mi | **169 mi** | 17 mi | 3,8 mi |
| Assunto | Família: avós, pais, irmãos, pet | Irmãos, primo, pais, a rotina da casa | Escola, turma, "criança de iPad", "antes × agora" | Histórias contadas em 1ª pessoa: medo, cidade, acidentes, amigos |
| Fala | Sem fala, só música | Não conferido com som | **Falas dubladas** em inglês, com legenda entre aspas | **Narração** em português, legenda palavra por palavra no meio da tela |
| Título na tela | Topo, branco, o vídeo todo | Topo, "POV: …" com emoji 💀😭 | Topo, com "**be like:**" em vermelho | Sem título fixo; a legenda faz esse papel |
| Visual | Bloco clássico, rosto trocado, casa realista com luz quente | Avatar moderno (cabelo, roupas), cores fortes, quarto e sala | "Noob" clássico, parque, escola, close no rosto | Avatar amarelo, bairro de casinhas, cozinha, rua |
| Marca d'água | Não vista | `@Mashles27` no meio da tela | Não vista | Não vista |

**Fórmulas de título que mais aparecem:**
- "When …" + situação de casa: "When mom calls your name then doesn't say anything".
- "POV: …": "POV: Cold at night, freezing in the morning".
- "… be like": "Having an imaginary battle against a kid be like".
- "… then vs now" / "… in 2026 vs 2050".
- "That cousin who …" / "Your little sibling …": um **tipo** de pessoa que todo mundo conhece.
- @v1tin: título curto e misterioso, em minúsculas: "o medo", "não atenda", "3:33", "as rachaduras".

**O que os quatro têm em comum:**
1. Uma situação que a criança **já viveu** (frio de manhã, irmão que copia, banheiro ocupado, acordar às 3 da manhã).
2. Elenco que se repete (família, irmãos, turma), com personagens que a criança reconhece.
3. Título ou legenda grande, que explica a piada em 1 s.
4. Close no rosto na hora da reação: a troca de rosto é a "atuação".
5. Nenhuma luta pesada. O "épico" aparece como imaginação de criança (@StreenMann: a batalha imaginária com foguete e dragão,
   17 milhões).

**O que separa cada um (e o que usamos):**
- **@YourNoobDude, curto e sem fala:** é o modelo para o **avulso** de 15 a 25 s, e o que mais combina com bipes.
- **@Mashles27, mais longo (~40 s) e com "POV":** mostra que dá para passar de 30 s se a situação tiver 3 atos.
  É o modelo para o **"POV"**.
- **@StreenMann, escola e imaginação:** traz o lado **épico de brincadeira**, que é a nossa luta de anime sem violência.
  Ele usa fala; nós trocamos por bipe + balão.
- **@v1tin, histórias longas em português:** prova que o vídeo de **90 a 150 s** funciona no Brasil, e esse tamanho cabe no
  pagamento do TikTok (mais de 1 minuto). Mas depende de narração. Com bipes, o equivalente é a **mini-saga** em partes.
- @StreenMann tem um vídeo marcado "TW: gore". Esse tipo fica **fora** do nosso limite.

**Banco de situações (ideias nossas, no mesmo espírito):**

| Casa | Escola | Irmãos e primos | Imaginação (épico) |
|---|---|---|---|
| O Wi-Fi cai no meio da partida | A professora chega de surpresa | O irmão copia tudo o que você faz | A briga de travesseiro vira luta de anime |
| A última fatia de pizza | Prova surpresa | O primo que come o lanche antes do filme | O avô conta como "venceu um dragão" |
| Barulho estranho às 3 da manhã | Trabalho em grupo em que só um trabalha | O irmão mais novo chora quando você joga | Corrida até o banheiro vira corrida de Fórmula 1 |
| A mãe pergunta "quem foi?" | O recreio de 15 minutos | Dividir o controle do videogame | O pet vira o "chefe final" |
| Arrumar o quarto em 1 minuto | O sinal toca no meio da resposta | O irmão dorme e fala sonâmbulo | O lanche da escola vira missão espacial |

### O mercado em geral

- A animação de Roblox é um dos nichos fortes do Shorts em 2026. Canais de animação com elenco e humor de situação
  crescem por volume ([ChannelCrawler, maio de 2026](https://channelcrawler.com/insights/top-growing-gaming-us-youtube-channels-in-may-2026)).
- A história vem antes do programa usado: o título e a primeira cena são o que mais pesa
  ([BloxDevGuides](https://bloxdevguides.com/guides/viral-roblox-animations/)).
- A maioria dos canais tem o primeiro empurrão (10 mil visualizações num vídeo) entre o **20º e o 40º envio**
  ([Eklipse](https://blog.eklipse.gg/beginner-guide-2/roblox-youtube-shorts-strategy.html)). Não desista antes disso.
- O tema "brainrot" foi o que mais cresceu no início de 2026
  ([ChannelCrawler, fevereiro](https://channelcrawler.com/insights/top-growing-gaming-us-youtube-channels-in-february-2026)),
  mas os personagens desse tema são de outras pessoas e jogos: **não usamos**.

### Regras das plataformas (conferir no app antes de contar com elas)

| Plataforma | Para ganhar dinheiro | Fonte |
|---|---|---|
| YouTube Shorts | 1.000 inscritos e 10 milhões de visualizações de Shorts em 90 dias. Para quem entrar a partir de **01/02/2027**, os números dobram | [Ajuda do YouTube](https://support.google.com/youtube/answer/72851), [blog do YouTube](https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/) |
| TikTok | 10 mil seguidores, 100 mil visualizações em 30 dias, dono com 18 anos ou mais, **só vídeos com mais de 1 minuto**. O Brasil está na lista; paga cerca de US$ 0,32 por mil visualizações | [Postfa.st](https://postfa.st/blog/tiktok-monetization-requirements), [Cut.pro](https://cut.pro/en/blog/how-much-creators-earn-on-tiktok-brazil-2026) |
| YouTube (política) | Vídeo "feito em série", com diferença só superficial entre um e outro, **não é monetizado** ("conteúdo inautêntico") | [TechCrunch, jul. 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/), [Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/) |
| Ganchos e repetição | Decisão de ficar nos primeiros 1 ou 2 s; final que emenda no começo faz assistir de novo | [vidIQ](https://vidiq.com/blog/post/viral-video-hooks-youtube-shorts/), [Social Media Examiner](https://www.socialmediaexaminer.com/youtube-shorts-hooks-and-curiosity-loops-that-explode-your-views/) |

---

## 2. Nosso formato

| Item | Regra |
|---|---|
| Elenco | Família **nossa**, com nomes, roupas e cores próprios (não copiar a família do @YourNoobDude). Cada um tem um timbre de bipe e um "jeito de reagir" fixo |
| Duração | **Avulso: 15 a 25 s** (Shorts e Reels). **POV: 30 a 45 s** (como @Mashles27). **Compilado: 61 a 75 s** (TikTok: junta 3 ou 4 avulsos com o mesmo tema). **Mini-saga inteira: 90 a 150 s** (TikTok, como o tamanho do @v1tin) |
| Título | Escrito no topo durante o vídeo inteiro, curto, com no máximo 2 linhas |
| Fala | Só bipes melódicos e balões curtos. A história precisa funcionar **sem ler e sem som** |
| Tema | Situação de casa, de escola, de irmãos, de avós, de pet, de videogame. Luta "épica" só como piada (o irmão vira herói de anime para pegar o último biscoito), sem sangue |
| Cenários | A casa da família é o cenário base. Variações: escola, mercado, praia, neve, festa e parque (mapa de animação: [07-mapa-de-animacao.md](07-mapa-de-animacao.md)) |

### Os 6 moldes de roteiro

| Molde | Título modelo | Como funciona |
|---|---|---|
| **Reações da família** | "Family reactions when…" | Uma situação; cada parente reage em 2 s; a última reação é a mais absurda |
| **… be like** | "Grandpa at the beach be like" | Um personagem faz o "jeito dele" em 3 ou 4 situações seguidas |
| **Antes × agora** | "Grandma now vs before" | Tela dividida ou corte: o mesmo momento em duas épocas |
| **POV** | "POV: you broke mom's vase" | Câmera na visão de quem assiste; a família vem até a câmera |
| **Turma de amigos** | "Grandpa's friend circle" | Cada amigo é um tipo engraçado, apresentado em 2 s |
| **Mini-saga** | "Lil bro becomes a hero (part 1)" | 3 a 5 partes, cada uma fecha com suspense; é aqui que entra a luta épica de anime |

---

## 3. Roteiro de um avulso (20 s)

| Tempo | O que acontece | Regra |
|---|---|---|
| 0–1,5 s | **Gancho**: a situação já está acontecendo (o cocô no tapete, a porta abrindo) | Nada de apresentação. Movimento ou som forte no 1º quadro |
| 1,5–15 s | **Escada de reações**: 4 a 6 personagens, 2 a 3 s cada | Cada reação é mais exagerada que a anterior. Troca de quadro a cada ~2 s |
| 15–19 s | **Virada**: a reação que ninguém espera (o avô, o pet, o bebê) | O som mais forte do vídeo fica aqui |
| 19–20 s | **Emenda**: o último quadro leva de volta ao primeiro | O vídeo recomeça sem a pessoa perceber o corte |

Para o **compilado do TikTok**: 3 ou 4 avulsos do mesmo tema, com o título trocando no topo, totalizando 61 a 75 s.

---

## 4. Procedimento de cada vídeo

O passo a passo técnico (roteiro compilado, gravação pelo MCP do Studio, montagem e conferências automáticas, com o som
sempre no quadro certo) está no [08-fluxo-gravacao-e-edicao.md](08-fluxo-gravacao-e-edicao.md). Abaixo, o que cada etapa
precisa garantir.

### 4.1 Roteiro (Claude escreve, o dono aprova)
1. Escolher o molde e a situação. Conferir na planilha de ideias que **não repete** a situação dos últimos 15 vídeos.
2. Escrever a **ficha do episódio**: título, cenário, elenco, e uma linha por tomada
   (tempo, câmera, quem, ação, rosto, balão, som).
3. Conferir: dá para entender sem som? A virada é uma surpresa? Tem algo que uma criança de 10 anos não deve ver?

### 4.2 Animação em Luau (no Studio)
1. A ficha vira um módulo Luau (`Episodios/EPxxx.luau`) que o **diretor de cena** executa sozinho:
   posiciona o elenco, troca rostos, toca animações e emotes, move a câmera e dispara os bipes no tempo certo.
2. Reaproveitar sempre: o elenco, a casa, as posições de câmera, a biblioteca de reações e o kit de sons.
   A voz com melodia segue os perfis do [02-elenco.md](02-elenco.md), seção 4.
3. Interface do jogo escondida, nenhuma janela do Studio aparecendo (a janela "[Server] problems" nunca).

### 4.3 Gravação (OBS)
- Em pé, num monitor virtual de 2160×3840, 60 fps, perfil "Shorts Vertical" do OBS ([05-camera-efeitos-e-gravacao.md](05-camera-efeitos-e-gravacao.md), seção 3).
- Uma tomada por "Play". Se algo sair errado, grava de novo: o episódio é sempre igual porque é script.

### 4.4 Montagem (script Python + FFmpeg)
- Recorte vertical **sem fundo desfocado**: a animação ocupa a tela toda.
- Título no topo do começo ao fim, legenda dos balões, trilha original, volume final em **-14 LUFS**.
- Texto fora das áreas cobertas pelos botões das redes (lado direito e faixa de baixo).

### 4.5 Conferência antes de publicar
- [ ] Folha de miniaturas: nenhum quadro preto, cortado ou com janela do Studio.
- [ ] Duração: avulso de 15 a 25 s, compilado acima de 61 s.
- [ ] Volume entre -15 e -13 LUFS.
- [ ] Sem música, personagem, nome ou som de terceiros.
- [ ] Sem violência pesada, sangue, palavrão, namoro além de "gostar de alguém", nem medo de verdade.

### 4.6 Publicação (feita pelo dono)
- O mesmo avulso no YouTube Shorts e no Reels; o compilado no TikTok. Arquivo limpo, **sem marca d'água** de outra rede.
- Título curto + `#roblox #robloxanimation`. Fixar um comentário com uma pergunta ("Who is your favorite?").
- Horários, títulos, hashtags e testes vêm da agenda do módulo de métricas ([guia 10](10-metricas-agenda-e-publicacao.md)).
- Ritmo inicial: **1 avulso por dia** e **1 compilado a cada 2 dias**. Subir o ritmo só se a qualidade se mantiver.

### 4.7 Medição (48 h depois de cada vídeo)
- Anotar: visualizações, % que assistiu até o fim, % que deslizou nos primeiros segundos, inscritos ganhos.
- A cada 10 vídeos: o molde com a melhor retenção ganha mais episódios, e o pior sai por 2 semanas.
- Tudo isso é feito pelo módulo de métricas ([guia 10](10-metricas-agenda-e-publicacao.md)): `produzir.py metricas`.

---

## 5. O que é original e o que não é

- **Pode:** o formato (reações da família, "be like", POV), avatares de bloco, humor de casa. Formato não tem dono.
- **Não pode:** copiar a família, as roupas, os rostos, os títulos exatos, as miniaturas ou as músicas do @YourNoobDude ou de
  qualquer outro canal; personagens de anime, de "brainrot" ou de outros jogos; sons de Undertale.
- Cada vídeo precisa de **situação, piada e montagem próprias**, para não cair na regra de "conteúdo inautêntico".

## 6. Público: geral (adolescentes e adultos)

**Decisão do dono em 14/12/2026:** o canal é de público geral e foca no público atual do Roblox, sem mirar em criança
pequena. Entre os jogadores com idade conferida, 38 % têm de 13 a 17 anos, 27 % têm 18 ou mais e 35 % têm menos de 13
([Roblox, fev. 2026](https://about.roblox.com/newsroom/2026/02/moving-beyond-self-reported-age)).

- **No YouTube, os vídeos vão como "não é feito para crianças".** Assim ficam ligados os comentários, o sininho e o
  anúncio personalizado, que os vídeos "feitos para crianças" perdem
  ([ajuda do YouTube](https://support.google.com/youtube/answer/9632097)).
- Essa marcação é uma **declaração legal** do dono, e o YouTube pode corrigi-la. Para ela continuar verdadeira, os
  roteiros e títulos falam com adolescentes e adultos:
  - situações de escola, trabalho, jogo, internet e família vistas por quem tem 13+;
  - humor de "todo mundo já passou por isso";
  - nada com cara de conteúdo para criança pequena (cantiga, alfabeto, cores, brinquedo de bebê).
- Se um vídeo for feito para crianças pequenas, ele precisa ser marcado como tal, vídeo por vídeo
  ([FTC](https://www.ftc.gov/business-guidance/blog/2019/11/youtube-channel-owners-your-content-directed-children)).
- TikTok e Instagram são para maiores de 13 anos. A conta do TikTok precisa estar no nome de um adulto (18+).
- Nunca pedir dado pessoal, foto, endereço ou contato de quem assiste.

## 7. Som

- **Bipes**: um timbre e um perfil de voz por personagem ([02-elenco.md](02-elenco.md), seção 4).
- **Trilha**: composta por script nosso. A trilha de anime do canal de referência **não** é opção:
  dá reclamação de direitos e tira o dinheiro do vídeo.
- **Músicas do Roblox** (biblioteca APM): só dentro do Roblox. Não use no vídeo (veja [04-sonoplastia-e-animacao.md](04-sonoplastia-e-animacao.md), seção 1).
- Música da moda: o dono pode pôr pelo app da rede, baixinha, na hora de publicar.

## 8. Próximas etapas

1. ~~Definir o elenco~~: feito em [02-elenco.md](02-elenco.md); roteiros em [03-roteiros.md](03-roteiros.md).
2. Montar o estúdio de shorts no Studio: o mapa já tem construtor ([07-mapa-de-animacao.md](07-mapa-de-animacao.md)); faltam o elenco, o diretor de cena e a biblioteca de reações.
3. Montagem e gravação: as peças do [08-fluxo-gravacao-e-edicao.md](08-fluxo-gravacao-e-edicao.md), seção 8, na ordem; o computador de gravação se prepara pelo [09-instalacao-pc-de-gravacao.md](09-instalacao-pc-de-gravacao.md).
4. Episódio piloto: 3 avulsos e 1 compilado, conferidos pela lista da seção 4.5.
