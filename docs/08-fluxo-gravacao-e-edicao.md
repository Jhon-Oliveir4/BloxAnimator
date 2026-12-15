# Fluxo de gravação e edição

Como cada episódio sai **com a mesma edição e o mesmo ritmo das referências**, sempre igual de um vídeo para o outro, e com
**o som no quadro certo**. Este guia junta as peças dos guias 03 a 07 num caminho só, do roteiro ao arquivo pronto para postar.

---

## 1. A ideia: um roteiro, um relógio, uma tomada

Áudio atrasado e edição desigual vêm da mesma origem: **cada etapa decidir o tempo por conta própria**. Por exemplo, o
animador mexe num plano, o editor corta "no olho" e o som é arrastado até parecer certo. Aqui ninguém decide o tempo à mão:

1. **Um roteiro:** tudo que acontece no vídeo é um evento com tempo, num arquivo só, o `episodios/EP001.json`. Os eventos são
   câmera, rosto, animação, fala, som, efeito e legenda.
2. **Um relógio:** o Studio e a montagem leem o **mesmo** arquivo. O Studio faz a imagem acontecer no tempo marcado. A
   montagem põe o som e os efeitos de tela **no mesmo tempo**.
3. **Uma tomada:** o episódio é gravado **inteiro, de uma vez**. Os cortes de câmera acontecem **dentro do Studio**: o
   diretor de cena troca a câmera no tempo marcado. A montagem não corta planos nem arrasta nada, então não há onde o som
   escorregar. Se algo sair errado, grava-se a tomada de novo. Ela é automática e leva só a duração do vídeo.

---

## 2. A edição das referências, peça por peça

Vem da decupagem quadro a quadro ([03-roteiros.md](03-roteiros.md), seção 1, e
[05-camera-efeitos-e-gravacao.md](05-camera-efeitos-e-gravacao.md), seção 2). Cada recurso tem **um lugar fixo** onde é
feito e **uma regra fixa**. É isso que deixa todos os episódios com a mesma cara.

| O que as referências fazem | Onde fazemos | Regra fixa |
|---|---|---|
| Plano novo a cada 1 a 2 s | Studio (o diretor troca a câmera) | De 1,5 a 3 s por plano; só o close de troca de rosto pode ficar até 3 s parado |
| Corte seco, sem transição | Studio | Troca de câmera instantânea; nada de "fade" entre planos |
| Gancho no 1º segundo | Roteiro | A ação já começa em andamento no quadro 1 |
| Close que cresce até o pico | Studio (câmera) | 3 planos que se aproximam: médio → close → close extremo |
| Lente grande-angular no rosto | Studio | FOV de 90 a 110 colado no rosto, nos momentos cômicos |
| Câmera torta no caos | Studio | Inclinação de até 8°, só no pico |
| Tremor | Studio (diretor de cena) | 4 tipos (pancada, explosão, terremoto, mão); no máximo 4 fortes por minuto |
| Troca de cor para marcar a virada | Studio (clima) | Um dos 5 climas do mapa ([07-mapa-de-animacao.md](07-mapa-de-animacao.md), seção 5) |
| Troca de rosto em sequência | Studio | Trocas a cada 0,3 a 0,5 s, no mesmo plano |
| Título fixo no alto, branco com uma palavra em vermelho | Montagem | Sempre o mesmo modelo, do 1º ao último quadro |
| Falas entre aspas, embaixo, em ciano | Montagem | Entram com o 1º bipe e saem 0,3 s depois do último |
| Clarão, linhas de velocidade, raios de glória, quadro de impacto | Montagem | Duração fixa por efeito (seção 5); no máximo 3 clarões por segundo |
| Aproximação rápida no golpe ("zoom soco") | Montagem | 6 quadros, de 100 % para 112 %, e volta em 10 quadros |
| Corte seco no pico, que emenda com o começo | Roteiro | O último quadro leva de volta ao gancho |

**O que ainda não sabemos das referências:** como é o **som** delas. Ninguém ouviu os vídeos: para isso é preciso baixar o
áudio, o que depende da sua autorização. Para medir, o que faltaria:
- quantos efeitos por segundo elas usam;
- se o corte cai na batida da música;
- o volume de cada camada.

Até lá, valem as regras do [04-sonoplastia-e-animacao.md](04-sonoplastia-e-animacao.md).

---

## 3. O fluxo, passo a passo

```mermaid
flowchart LR
  A[1. Roteiro<br>tabela do 03] --> B[2. Compilar<br>EP001.json]
  B --> C{3. Conferir o<br>roteiro}
  C -- erro --> A
  C -- ok --> D[4. Gravar a tomada<br>Studio + OBS]
  D --> E{5. Conferir a<br>gravação}
  E -- tranco --> D
  E -- ok --> F[6. Montar<br>imagem + som]
  F --> G{7. Conferências<br>automáticas}
  G -- falha --> F
  G -- ok --> H[8. Você assiste<br>no celular e posta]
```

| # | Passo | Quem faz | Ferramenta | O que sai |
|---|---|---|---|---|
| 1 | **Roteiro** na tabela do [03-roteiros.md](03-roteiros.md), seção 4 | Claude escreve, você aprova | — | `episodios/EP001.md` |
| 2 | **Compilar:** transforma a tabela em eventos com tempo exato (seção 7) | script | `compilar_episodio.py` | `EP001.json` e `EP001.luau` |
| 3 | **Conferir o roteiro** antes de gravar (seção 6.1) | script | `compilar_episodio.py` | lista de erros, ou "pronto para gravar" |
| 4 | **Gravar:** pelo MCP do Studio, o Claude carrega o episódio no place, liga a gravação do OBS, dá Play, lê o registro de tempos e para tudo no fim (seção 9). O diretor de cena faz a cena sozinho | Claude, com você olhando | Studio (MCP) + OBS | `tomada.mp4` e o registro de tempos |
| 5 | **Conferir a gravação:** acha as claquetes, mede o recorte e procura trancos | script | `conferir_gravacao.py` (pronto) | `tomada.json`, ou "grave de novo" |
| 6 | **Montar:** recorta, põe título, legendas, efeitos de tela e todo o som, e gera o vídeo longo e o corte curto | script | `montar_short.py` | `EP001_final.mp4`, `EP001_curto.mp4` |
| 7 | **Conferências automáticas** (seção 6.2) | script | `montar_short.py` | relatório, ou o motivo da falha |
| 8 | **Assistir no celular** (alto-falante a 50 % e fone) e postar | você | — | publicação |

Os passos 2, 3, 5, 6 e 7 rodam com **um comando só** (`produzir.py EP001`), que para no primeiro erro e diz o que fazer.

---

## 4. Por que o som não atrasa: as 7 travas

| # | Trava | O que evita |
|---|---|---|
| 1 | **Tempo planejado.** O diretor de cena agenda cada evento pelo relógio (`os.clock`), não pela contagem de quadros. Se o Studio ficar mais lento, o evento acontece no tempo certo assim mesmo | a imagem andar mais devagar que o som |
| 2 | **Claquete de começo e de fim.** Um quadro branco de 6 quadros no começo marca o tempo zero. Outro igual no fim confere se a gravação durou exatamente o planejado. Diferença maior que 1 quadro faz o script pedir uma nova tomada | o OBS começar antes, e o vídeo "esticar" |
| 3 | **Pré-rolo fixo de 1 s.** O episódio começa exatamente 60 quadros depois da claquete. A montagem corta pelo **número do quadro**, não por segundos aproximados | o corte inicial cair meio quadro fora |
| 4 | **Registro do que aconteceu de verdade.** O diretor de cena escreve na Saída (Output) do Studio o tempo real de cada evento. O Claude lê a Saída pelo MCP e salva o registro ao lado da tomada. A montagem usa esse tempo real, e não o planejado. Uma travadinha do Studio leva o som junto | o som sair antes de um evento que atrasou |
| 5 | **Trancos barram a tomada.** O `conferir_gravacao.py` acha quadro repetido ou perdido. Se houver tranco perto de um evento, a tomada é refeita | imagem pulando no meio de um golpe |
| 6 | **Sons preparados uma vez.** Cada arquivo da biblioteca é aparado: sai o silêncio do começo. O ponto de ataque (onde está o "pá") fica medido num `sons.json`. A montagem encaixa **o ataque** no tempo do evento, não o começo do arquivo | um efeito com 80 ms de silêncio no começo soar atrasado |
| 7 | **Arquivo final no mesmo relógio.** A imagem sai em 60 quadros constantes e o som em 48 kHz, os dois começando no zero, e cada som posto pela amostra exata. No fim, o script confere se as durações da imagem e do som batem dentro de 1 quadro | atraso criado na hora de juntar imagem e som |

**Ajustes finos que o ouvido pede** (a 60 quadros por segundo; detalhes no 04, seção 4):
- o impacto entra **1 quadro antes** do contato;
- o whoosh começa **4 a 6 quadros antes** do movimento;
- o "tum" de revelação entra **no corte**;
- o passo entra no marcador do pé, que vem da própria animação.

Esses ajustes são regras do compilador, não do editor: valem para todos os episódios do mesmo jeito.

**Bipes e boca:** a voz em bipes é gerada **antes** da gravação, no passo 2. Assim o compilador sabe quanto dura cada fala e
manda o Studio abrir e fechar a boca e trocar o rosto nesses tempos. Na montagem entra o mesmo arquivo de bipes que deu os
tempos: não tem como a fala e a boca se desencontrarem.

---

## 5. Padrão visual único (vale para todos os episódios)

Fica num arquivo só, `montagem/estilo.json`, que o `montar_short.py` lê. Mudar o estilo é mudar esse arquivo, e muda em
todos os episódios.

| Elemento | Padrão |
|---|---|
| Formato | 1080×1920, 60 quadros constantes, H.264 (`crf 16`), cor BT.709, AAC 48 kHz e 256 kbps, -14 LUFS |
| Área segura | nada importante nos 250 px de cima, nos 420 px de baixo e nos 140 px da direita |
| Título | no alto, dentro da área segura; branco com contorno preto e uma palavra em vermelho; fonte e tamanho fixos; entra com "pop" de 6 quadros no quadro 1 |
| Falas | embaixo, dentro da área segura; ciano, entre aspas, até 2 linhas |
| Clarão | 6 quadros (branco ou da cor do momento); no máximo 3 por segundo; nunca vermelho forte piscando |
| Quadro de impacto | 2 quadros em alto contraste |
| Zoom soco | 6 quadros na ida (100 → 112 %) e 10 na volta |
| Linhas de velocidade e raios | duram o plano inteiro, com entrada de 4 quadros |
| Nitidez | a mesma leve, em todos (`unsharp=5:5:0.4`) |

---

## 6. Conferências automáticas

### 6.1 Antes de gravar (o roteiro)

O compilador recusa o episódio e diz a linha do problema quando:
- o 1º segundo não tem ação;
- um plano passa de 3 s, fora o close de troca de rosto;
- há mais de 3 clarões em 1 segundo ou mais de 4 tremores fortes no minuto;
- há dois whooshes a menos de 0,15 s;
- um som do roteiro não existe na biblioteca;
- a legenda não cabe em 2 linhas;
- o corte curto, marcado no roteiro, não fica entre 20 e 26 s.

### 6.2 Depois de montar (o vídeo)

O `montar_short.py` só entrega o vídeo se passar em tudo:

| Conferência | Como | Passa se |
|---|---|---|
| Sincronia | as durações da imagem e do som e o tempo zero dos dois | diferença ≤ 1 quadro (17 ms) |
| Ritmo | detecção de corte de cena (`scdet`) no vídeo final | 1 plano novo a cada 1,5 a 3 s em média, como as referências |
| Volume | `ebur128` | entre -15 e -13 LUFS, pico ≤ -1,5 dBTP |
| Clarões | brilho médio de cada quadro | no máximo 3 picos de brilho por segundo |
| Silêncio por engano | `silencedetect` | nenhum buraco de som fora dos silêncios marcados no roteiro |
| Formato | `ffprobe` | 1080×1920, 60 quadros, BT.709, AAC 48 kHz |
| Folha de miniaturas | 1 quadro por segundo, com o segundo escrito | você bate o olho antes de assistir |

**Teste de sincronia da máquina:** uma vez, e de novo sempre que mudar o PC, o OBS ou a placa de vídeo, grava-se o
episódio de teste `EP000`. São 20 s com um clarão no Studio e um bipe no mesmo tempo, uma vez por segundo. O script mede no
vídeo final a distância entre cada clarão e cada bipe. Passa se ficar abaixo de 1 quadro.

---

## 7. O episódio compilado (`EP001.json`)

O compilador lê a tabela do roteiro e escreve tudo em tempo exato. As variações de som são sorteadas com **semente fixa**:
compilar de novo dá o mesmo resultado.

```json
{
  "episodio": "EP001",
  "fps": 60,
  "preRolo": 1.0,
  "duracao": 62.0,
  "titulo": { "texto": "When the Wi-Fi goes out", "destaque": "Wi-Fi" },
  "corteCurto": [[0.0, 7.0], [24.0, 31.5], [45.0, 62.0]],
  "eventos": [
    { "t": 0.00, "tipo": "camera", "marca": "Camera_Sala_Aberto", "fov": 70 },
    { "t": 0.00, "tipo": "clima", "nome": "dia_quente" },
    { "t": 0.00, "tipo": "som", "som": "ambiente/casa_dia", "camada": "ambiente" },
    { "t": 0.20, "tipo": "anim", "quem": "Snuffles", "anim": "morder", "som": "impacto/crunch", "ancora": "contato" },
    { "t": 1.10, "tipo": "som", "som": "musica/parar" },
    { "t": 1.50, "tipo": "camera", "marca": "Camera_Sala_Sofa_Close", "fov": 50 },
    { "t": 2.60, "tipo": "fala", "quem": "Zuko", "texto": "NOOO!", "perfil": "grito", "duracao": 0.72 },
    { "t": 2.60, "tipo": "rosto", "quem": "Zuko", "rosto": "P-grito" },
    { "t": 2.62, "tipo": "tela", "efeito": "zoom_soco" },
    { "t": 2.62, "tipo": "tremor", "nome": "pancada" }
  ]
}
```

- **Os eventos que vão para o Studio** (`camera`, `clima`, `anim`, `rosto`, `tremor`, `vfx`) também saem no `EP001.luau`.
  O Claude põe esse módulo no place pelo MCP. Sem o MCP, você cola o módulo à mão.
- **Os eventos que vão para a montagem** (`som`, `fala`, `tela`, `legenda`) ficam no JSON.
- **O tempo de cada evento** é contado a partir do fim do pré-rolo. O registro da tomada traz o tempo real de cada evento do
  Studio, e a montagem prefere esse ao planejado (trava 4).

---

## 8. As peças construídas e como usar

Construídas em 14/12/2026 (pedido: "gerar animações prontas e vídeos finalizados com edição complexa e profissional no
menor tempo possível"). Nenhuma usa pacote de fora: só Python, FFmpeg e o Studio.

| # | Peça | O que faz |
|---|---|---|
| 1 | `montagem/gerar_sons.py` + `preparar_sons.py` | Geram a biblioteca de sons por síntese (27 sons, 92 arquivos, sem nada baixado; `sons/LEIA.md`). Medem o ataque e o pico de cada um e escrevem o `sons/sons.json` (trava 6) |
| 2 | `montagem/compilar_episodio.py` + `montagem/bipes.py` | Roteiro → `saida/EP/EP.json` + `EP.luau`. Gera as vozes em bipes, põe os passos e os sons das marcas das animações no quadro certo, aplica os ajustes de ouvido (impacto 1 quadro antes, whoosh 5 antes) e confere as regras da seção 6.1 |
| 3 | `studio/Diretor.luau` + `studio/RodarEpisodio.server.luau` | Toca o episódio pelo relógio: claquetes, câmeras com movimento, poses R6 por dados, caminhada com ritmo de passos, rostos, aceno de cabeça em cada bipe, respiração, tremores e clarões. Escreve na Saída o tempo real de cada evento (trava 4) |
| 4 | `montagem/montar_short.py` + `montagem/estilo.json` | Monta e confere o vídeo. Recorta pelo quadro da claquete e confere a claquete de fim. Aplica zoom soco, clarão, quadro de impacto, linhas de velocidade e raios. Põe o título com a palavra em destaque, as falas e as onomatopeias com animação de entrada. Mixa o som na amostra exata: a música abaixa sozinha na fala, há eco curto na voz e o volume é ajustado em duas passadas. Faz o corte curto, a folha de miniaturas e as conferências da seção 6.2 |
| 5 | `montagem/produzir.py` + `montagem/obs_controle.py` | Um comando por etapa. O controle do OBS usa o protocolo WebSocket 5, escrito só com a biblioteca padrão, e a senha fica na variável `OBS_WS_SENHA` |
| 6 | `episodios/EP000.json` | Teste de sincronia: 19 clarões no Studio com 19 bipes. A montagem mede a distância clarão × bipe no vídeo final |
| 7 | `episodios/DEMO.json` | Exemplo que usa todos os recursos (não é para postar) |
| — | `montagem/testes/` | 36 testes que rodam sem FFmpeg e sem Studio: `python -m unittest discover -s montagem/testes` |

### 8.1 Como escrever o roteiro (`episodios/EPxxx.json`)

O roteiro é escrito **por plano**, e os tempos `t` contam do começo de cada plano. O compilador transforma tudo em tempo
absoluto.

```json
{
  "episodio": "EP001", "semente": 1,
  "titulo": {"texto": "When Dad loses the remote", "destaque": "remote"},
  "elenco": {"Bubba": "Sala_Sofa", "Ruby": "Porta_Frente"},
  "corteCurto": [[0.0, 12.0], [30.0, 41.0]],
  "planos": [
    {"camera": "Sala_Aberto", "dur": 2.0, "clima": "dia_quente", "mover": "empurrar", "quanto": 2.5, "eventos": [
      {"t": 0,   "tipo": "anim", "quem": "Bubba", "anim": "sentar"},
      {"t": 0.9, "tipo": "fala", "quem": "Bubba", "texto": "Movie time!"}
    ]}
  ]
}
```

| Campo do plano | Valores |
|---|---|
| `camera` | nome da marca sem o "Camera_" (guia 07) |
| `dur` | segundos (de 1,5 a 3, guia 08, seção 2) |
| `fov` | opcional; sem ele vale o da marca |
| `mover` + `quanto` | `empurrar`, `recuar`, `subir`, `lateral` (studs, com curva suave) |
| `inclinar` | graus (câmera torta, até 8, só no pico) |
| `clima` | `dia_quente`, `noite_roxa`, `imaginacao`, `estudio`… (guia 07) |

| Evento (`tipo`) | Campos | Efeito |
|---|---|---|
| `anim` | `quem`, `anim` (ação da biblioteca ou `ks:<Nome>`), `ancora` opcional | Com `ancora`, o `t` é o instante da marca (ex.: o `Impacto` do tombo cai exatamente no `t`) |
| `andar` | `quem`, `para` (marca de ator), `dur`, `modo` (`andar`, `correr`, `correr_de_desenho`), `chao` | O personagem anda no ritmo de passos dele; um som de passo por contato do pé |
| `posicionar` | `quem`, `marca` | Põe o personagem na marca |
| `rosto` | `quem` + `rosto`, ou `rostos` + `cada` | Troca de rosto, ou a sequência de rostos |
| `fala` | `quem`, `texto`, `perfil` (`normal`, `pergunta`, `grito`, `brava`, `sussurro`) | Bipes + legenda ciano entre aspas + aceno de cabeça em cada bipe |
| `som` | `som`, `vol`, `pan`, `ate` (para ambiente e música), `sem_ajuste`, `do_inicio` | O ataque do som cai no `t`; com `do_inicio: true` é o começo do arquivo que cai no `t` (áudio de referência dublado) |
| `tremor` | `nome` (`pancada`, `explosao`, `terremoto`, `mao`) | Tremor da câmera no Studio |
| `tela` | `efeito` (`zoom_soco`, `clarao`, `impacto`, `linhas`, `raios`), `dur` | Efeito na montagem, com a duração fixa do `estilo.json` |
| `texto` | `texto`, `dur` | Onomatopeia grande que entra com "pop" ("BONK!") |
| `silencio` | `dur` | Silêncio de propósito: a música e o ambiente somem; a conferência de silêncio aceita |
| `repetir` | `cada`, `vezes`, `eventos` | Repete um grupo de eventos |

### 8.2 Como produzir um episódio

No computador de gravação, na pasta do repositório:

1. `python montagem/produzir.py sons`: gera e mede a biblioteca de sons. Rode uma vez, e de novo só quando ela mudar.
2. `python montagem/produzir.py compilar EP001`: corrija o que ele apontar até aparecer "Pronto para gravar".
3. No Studio, pelo MCP ou à mão:
   - `ServerStorage.BloxAnimator.Diretor` e `.Claquete`: os dois arquivos de `studio/`;
   - `ServerStorage.BloxAnimator_Episodios.EP001`: o conteúdo de `saida/EP001/EP001.luau`;
   - `ServerScriptService.RodarEpisodio`: o `studio/RodarEpisodio.server.luau`;
   - o atributo `BloxEpisodio` = `EP001` no `workspace`.
4. `python montagem/produzir.py gravar EP001 iniciar`, depois Run (F8) no Studio. O diretor confere o place, bate a
   claquete, roda e bate a claquete de fim.
5. Copie as linhas `BLOX|` da Saída para `saida/EP001/registro.txt` (pelo MCP, o Claude faz isso). Depois rode
   `python montagem/produzir.py gravar EP001 parar`, que mostra o arquivo gravado.
6. `python montagem/produzir.py montar EP001 --tomada <arquivo> --registro saida/EP001/registro.txt`.

O resultado sai em `saida/EP001/`: `EP001_final.mp4`, `EP001_curto.mp4`, `folha.jpg` e `relatorio.json`.

**Não verificado:**
- **O registro na Saída:**
  - o caminho principal é o MCP ler a Saída;
  - o reserva é o arquivo de log da pasta `%LOCALAPPDATA%\Roblox\logs`;
  - se nenhum dos dois funcionar, a montagem usa o tempo planejado, e a trava 5 (trancos) passa a ser a proteção principal;
  - nenhum dos dois caminhos foi testado ainda.
- **A RTX 3060:** falta ver se ela grava sem tranco em 2160×3840 com a iluminação Future. O EP000 mostra isso.
- **O som das referências:** ninguém ouviu. As regras de som do 04 são o ponto de partida até a medição.
- **As peças da seção 8 só rodaram em teste** (36 testes, sem FFmpeg e sem Studio). Neste computador não há FFmpeg nem Roblox.
  Ainda falta ver no computador de gravação:
  - se o diretor, rodando no servidor em Run (F8), comanda a câmera do Studio. Se não comandar, ele passa a rodar num
    LocalScript em Play;
  - se o sentido de cada eixo das juntas R6 bate com a biblioteca (x > 0 = para a frente). O `DEMO` mostra isso no 1º
    ensaio, e um eixo trocado se corrige numa linha (`JUNTAS` no `Diretor.luau`);
  - se a animação `ks:<Nome>` toca sem publicar (`KeyframeSequenceProvider`);
  - se o FFmpeg acha a fonte "Arial Black" para o título e as falas (`estilo.json`, campo `fonte`);
  - o tempo de montagem: a mixagem em Python leva cerca de 20 s num episódio de 60 s com muitos sons.

---

## 9. Com o MCP do Roblox Studio (no computador de gravação)

O MCP liga o Claude ao Studio aberto. Com ele, o Claude roda código no place, lê a Saída, dá Play e para, e coloca modelos
da loja. Isso tira de você os passos manuais e fecha a trava 4. A instalação está no
[09-instalacao-pc-de-gravacao.md](09-instalacao-pc-de-gravacao.md).

**Como fica a gravação de um episódio:**

1. **Preparar o place:**
   - o Claude roda o `ConstruirMapa` se o mapa mudou ([07-mapa-de-animacao.md](07-mapa-de-animacao.md));
   - põe no place o `EP001.luau` e o diretor de cena;
   - confere pela Saída se o elenco, as marcas de câmera e os rostos do episódio existem.
2. **Ensaio rápido:**
   - o Claude dá Play, deixa o episódio rodar sem gravar e para no fim;
   - pelo registro na Saída, confere se cada evento aconteceu no tempo, sem erro;
   - nada é gravado ainda.
3. **Tomada:**
   - o `obs_controle.py` liga a gravação do OBS pelo controle remoto do próprio OBS (o WebSocket, que já vem no OBS 28 ou mais
     novo);
   - o Claude dá Play;
   - o diretor bate a claquete, faz o pré-rolo de 1 s, roda o episódio e bate a claquete de fim;
   - o Claude lê o registro, para o Play e desliga a gravação;
   - o registro é salvo como `tomada.eventos.json`.
4. **Daí em diante é o fluxo da seção 3**, do passo 5 em diante: conferir, montar e as conferências automáticas.

**Também pelo MCP:**
- **Lugares vazios do mapa (as caixas azuis):** o Claude busca na loja o modelo de cada tipo, preferindo os da conta Roblox.
  Ele guarda o modelo em `ServerStorage.BloxAnimator_Modelos`, roda o `Mobiliar()` e confere quantos lugares ficaram vazios.
- **Elenco:** o Claude veste os personagens com as peças prontas da loja ([02-elenco.md](02-elenco.md)) e salva o resultado
  no place.
- **Conferência visual:** o MCP não tira foto da tela. Para ver o resultado, o Claude usa a captura de tela do computador.

**Regras do MCP:**
- Ele lê e muda o place aberto: trabalhe só no place `BloxAnimator - Mapa`, com os outros places fechados.
- **Publicar o place no Roblox** (File → Publish) só com a sua autorização: é como publicar na internet.
- A senha do controle remoto do OBS é você quem coloca, numa variável do Windows (seção 5 do guia 09). O Claude nunca vê a
  senha.
- Modelo da loja sempre passa pela limpeza do construtor (sem scripts), mesmo quando quem colocou foi o Claude.
