# Sonoplastia e animação

Como cada som entra no tempo certo e no volume certo, e como a animação é feita de verdade (quadro a quadro, nunca um
personagem andando com WASD e a câmera seguindo). Vale para todo episódio de [10-roteiros.md](10-roteiros.md), com as
vozes de [09-elenco.md](09-elenco.md). Pesquisa feita em 14/12/2026.

---

## 1. O que a pesquisa mostrou

### Direitos do som

| Fonte | Pode usar no vídeo monetizado? | Fonte da informação |
|---|---|---|
| **Sons e músicas da loja do Roblox** | **Não.** São licenciados para uso **dentro** do Roblox. As músicas da Epidemic Sound na loja do Roblox exigem assinatura própria para YouTube e TikTok | [Epidemic Sound via Mubert](https://mubert.com/blog/roblox-epidemic-sound-music-creator-store-moments), [documentação do Roblox](https://create.roblox.com/docs/en-us/audio/assets), [fórum do Roblox](https://devforum.roblox.com/t/can-i-use-roblox-music-for-trailers/217543) |
| **Kenney** (pacotes de áudio: RPG Audio com passos, roupas e objetos; UI Audio; Interface Sounds; Sci-fi Sounds) | **Sim.** CC0: uso comercial, sem pedir permissão e sem crédito obrigatório | [kenney.nl](https://www.kenney.nl/assets/rpg-audio) |
| **Sonniss GDC Bundle** (milhares de efeitos profissionais em WAV, um pacote por ano) | **Sim, nos anos anteriores** (uso comercial, sem crédito). Conferir a licença do pacote do ano antes de usar | [Bedroom Producers Blog, 2026](https://bedroomproducersblog.com/2026/03/16/sonniss-gdc-2026-bundle/), [80.lv](https://80.lv/articles/the-gameaudiogdc-bundle-by-sonniss) |
| **Biblioteca de Áudio do YouTube** | **Sim**, e não gera reclamação de direitos (Content ID) | [Ajuda do YouTube](https://support.google.com/youtube/answer/3376882) |
| **Pixabay** (efeitos) | **Sim**, mas alguns autores registram o som no Content ID. Guardar o link, o nome do arquivo e o resumo da licença de cada download | [FAQ do Pixabay](https://pixabay.com/service/faq/) |
| **Gerados por nós** (ZzFX, jsfxr, bfxr ou script Python) | **Sim.** O som é nosso | seção 2 |

**Consequência:** na gravação, **o som do jogo fica desligado**. Todo som do vídeo entra na **montagem**, de uma biblioteca
nossa com licença conferida, no segundo exato que o roteiro manda (seção 4). Isso resolve os direitos e o tempo ao mesmo
tempo.

### Como as referências usam o som

- **@YourNoobDude:** credita música na página: a trilha de anime "You Say Run" (Yuki Hayashi), que tem dono. **Não fazemos
  isso.**
- **@Mashles27, @StreenMann e @v1tin:** nenhum vídeo da amostra (6 vídeos) credita música. O áudio é deles: falas dubladas
  (@StreenMann), narração (@v1tin) e efeitos.
- **Não verificado:** **ninguém ouviu** os vídeos de referência ainda. As miniaturas da linha do tempo não têm som. Medir o
  volume e a quantidade de efeitos exige baixar o áudio, o que precisa da autorização do dono.

### Repositórios do GitHub (lidos, nada instalado)

| Repositório | Estrelas | Licença | Para quê | Decisão |
|---|---|---|---|---|
| [rojo-rbx/rojo](https://github.com/rojo-rbx/rojo) | 1.966 | MPL-2.0 | Levar o código e os arquivos do episódio (JSON) para o Studio | **Usar.** Ferramenta padrão, desde 2017 |
| [fraktality/spr](https://github.com/fraktality/spr) | 151 | MIT | Molas: o pompom balança, a capa ondula, o corpo "quica" ao parar | **Usar** |
| [Sleitnick/RbxCameraShaker](https://github.com/Sleitnick/RbxCameraShaker) | 131 | MIT | Tremor de câmera em impacto, explosão e poder | **Usar** |
| [bstummer/CutsceneService](https://github.com/bstummer/CutsceneService) | 11 | MIT | Câmera em curvas suaves (Bézier) entre vários pontos, com plugin de pré-visualização | **Usar** para travellings |
| [EgoMoose/character-animate](https://github.com/EgoMoose/character-animate) | 23 | MIT | Troca o script de animação padrão; permite controlar o estado do personagem à mão | **Usar** como base de respiração e piscada |
| [Cautioned/Blender-Animations-Plugin](https://github.com/Cautioned/Blender-Animations-Plugin) | 136 | GPL-3.0 | Animar no Blender e levar para o Roblox, com sincronização ao vivo | **Usar** como ferramenta (o código dele não entra no nosso) |
| [MaximumADHD/Moonlite](https://github.com/MaximumADHD/Moonlite) | 75 | **sem licença** | Toca dentro do jogo as cenas feitas no Moon Animator 2 (personagens, câmera e propriedades) | **Só com cuidado:** sem licença, o código é do autor. Pedir permissão a ele ou fazer um tocador nosso |
| [KilledByAPixel/ZzFX](https://github.com/KilledByAPixel/ZzFX) | 833 | MIT | Gerador de efeitos curtos (pop, plim, whoosh de desenho, bipes) | **Usar** para gerar sons nossos |
| [grumdrig/jsfxr](https://github.com/grumdrig/jsfxr) | 282 | Unlicense | Gerador de efeitos estilo 8-bit | **Usar** |
| [increpare/bfxr2](https://github.com/increpare/bfxr2) | 380 | MIT | Gerador de efeitos com mais tipos de som | **Usar** |

**Não usar:**
- **Cópias piratas do Moon Animator** (existe uma no GitHub). O Moon Animator 2 é comprado na loja do Roblox.
- **Repositórios de golpe** que apareceram na busca: "aimbot", instaladores de "glitch", projetos sem licença criados no
  mesmo dia com nome copiado.
- **Pacotes de "skills" de IA** criados há 1 ou 2 meses com milhares de estrelas (por exemplo, `EL4CTEO/blender-skills` e
  `artemnovitckii/claude-animation-skills`, com 562 e 412 cópias). Estrela não prova segurança. Podem ser lidos como ideia,
  mas **não se instalam** sem revisar o código.

---

## 2. A biblioteca de sons

Pasta `audio/sfx/<categoria>/`, um arquivo por variação: `passo_grama_01.wav` … `passo_grama_06.wav`. **Cada som tem pelo
menos 4 variações**, sorteadas sem repetir a mesma duas vezes seguidas, senão vira "metralhadora". Ao lado de cada pasta, um
`LICENCAS.md` com a origem e a licença de cada arquivo.

| Categoria | Sons (cada um com 4 a 8 variações) | Origem sugerida |
|---|---|---|
| **Passos** por chão | madeira, piso frio, tapete, grama, terra, asfalto, neve, água rasa, escada | Kenney RPG Audio, Sonniss |
| **Passos** por jeito | andar, correr, ponta dos pés, pulo, aterrissagem, escorregão | Kenney, Sonniss |
| **Passos** por personagem | Tito (pesado e lento), Zuzu (botas de borracha que rangem), Bea (passo rápido), Pudim (patinhas + unhas no piso) | Sonniss + edição |
| **Roupas** | pano, capa de chuva farfalhando, sentar no sofá, deitar na cama | Kenney RPG Audio (roupas) |
| **Portas** | maçaneta, abrir, ranger, fechar, bater, trinco, batida na porta, campainha, porta de geladeira, janela | Sonniss |
| **Casa e objetos** | prato, copo, talher, caixa de pizza, controle, notificação de celular, câmera do celular, TV liga/desliga, chiado de TV, papel, livro, tricô | Kenney, Sonniss |
| **Impacto de desenho** | "boing", "bonk", almofada ("pof"), tombo no chão, cair sentado, "tum" de revelação, batida grave | ZzFX/jsfxr + Sonniss |
| **Movimento** | whoosh curto, whoosh longo, swish, voo do chinelo, salto, corrida de desenho (pernas girando) | ZzFX + Sonniss |
| **Espanto e susto** | "dun!" grave, risco de disco, subida tensa, coração batendo, sino de alerta | gerados por nós |
| **Comemoração** | fanfarra curta, confete, palmas, "yay" em bipes, moeda | Kenney UI/Interface, ZzFX |
| **Risada** | risada em bipes (feita pela voz do personagem, seção 5), risadinha abafada | voz do elenco |
| **Gritos** | grito em bipes (perfil grito), sem voz humana | voz do elenco |
| **Água** | torneira, respingo, gota, poça, chuva fraca e forte, cachoeira de lágrimas (desenho) | Sonniss |
| **Ambiente (fundo contínuo)** | casa de dia (geladeira, relógio), casa à noite (grilos), quintal (pássaros, vento leve, grama), escola (crianças longe), rua, chuva, mundo da imaginação (vento épico) | Sonniss, Kenney |
| **Vento** | brisa, rajada, ventania, vento de poder (aura) | Sonniss + ZzFX |
| **Poder e magia** | carga de energia, aura, raio, brilho, transformação | ZzFX + Sonniss |
| **Tela** | título entrando ("pop"), texto aparecendo, contagem "3… 2… 1…" | Kenney Interface |

---

## 3. Volumes

Medidos no vídeo final. O alvo final de **-14 LUFS** é o mesmo dos anúncios ([04-audio-vozes-trilha.md](04-audio-vozes-trilha.md)).

| Camada | Nível | Regras |
|---|---|---|
| **Vozes em bipes** | pico -12 dBFS, cerca de -20 LUFS enquanto fala | Sempre acima da música. Abaixa 3 dB se houver impacto no mesmo instante |
| **Impactos e "tum"** | pico -6 dBFS | O som mais alto do vídeo. **Silêncio de 0,2 a 0,3 s antes** do impacto principal (a música para): é o silêncio que faz o impacto |
| **Movimento (whoosh)** | pico -14 dBFS | Nunca dois whooshes em menos de 0,15 s |
| **Portas e objetos** | pico -16 dBFS | Mais baixo quando a câmera está longe |
| **Passos** | pico -24 a -28 dBFS | Mais altos no close, mais baixos no plano aberto. Esquerda e direita conforme o personagem está na tela |
| **Ambiente** | -36 a -40 LUFS, contínuo | **Nunca zero** (silêncio total soa como erro), a não ser num "silêncio" de propósito do roteiro |
| **Música** | -22 LUFS sem fala; abaixa 8 dB quando alguém fala | O mesmo abaixamento automático dos anúncios |
| **Final** | **-14 LUFS**, pico real -1,5 dBTP | `loudnorm` no fim, como nos anúncios |

**Teste obrigatório:** ouvir o vídeo no alto-falante do celular a 50 % do volume **e** no fone. Se alguma voz incomodar ou
algum passo sumir, voltar à tabela.

---

## 4. Tempo: um único relógio para imagem e som

O problema que isto evita: o som entrar antes ou depois do movimento. A regra é ter **uma fonte só para o tempo**.

1. **O episódio é um arquivo JSON** (`episodios/EP001.json`): cada cena, cada ação e cada som têm um tempo em segundos. O
   Rojo leva esse JSON para o Studio (ele vira um módulo); o script de montagem em Python lê **o mesmo** arquivo.
2. **Os passos vêm da animação.** Toda animação de andar, correr ou pular tem **marcadores** no quadro em que o pé toca o
   chão (`Pe_E`, `Pe_D`, `Aterrissa`). Uma tabela `animacoes.json` guarda esses tempos. O script calcula cada passo: início da
   caminhada + tempo do marcador, com o chão da cena (grama, madeira…) e o personagem.
3. **Claquete no começo:** o primeiro quadro gravado é um flash branco de 2 quadros. A montagem acha esse flash na gravação
   (FFmpeg) e alinha o tempo zero do JSON com ele. Assim o som cai no quadro certo mesmo que o OBS tenha começado antes.
4. **Na gravação, o som do jogo fica mudo.** Todo áudio entra na montagem.

**Ajustes finos de tempo (a 60 quadros por segundo):**

| Som | Quando entra |
|---|---|
| Passo | no quadro do contato do pé (o marcador) |
| Impacto | **1 quadro antes** do contato visual (o ouvido percebe o som um pouco depois) |
| Whoosh | começa **4 a 6 quadros antes** do movimento rápido e termina com ele |
| Porta | a maçaneta no toque; o rangido dura o giro inteiro; a batida no quadro em que a porta fecha |
| "Tum" de revelação | no **corte** para o plano da revelação |
| Bipes de voz | começam junto com o balão; o balão some 0,3 s depois do último bipe |
| Ambiente | entra 0,5 s antes da cena e sai em 0,3 s depois do corte (nunca corta seco, a não ser de propósito) |

**Formato de um som no episódio:**

```json
{ "t": 1.50, "som": "impacto/crunch", "vol": -8, "pan": 0.0, "obs": "Pudim morde o cabo" }
```

`t` em segundos, `vol` em dB em relação ao nível da camada, `pan` de -1 (esquerda) a 1 (direita).

**Exemplo, os primeiros 7 s do EP001:**

| t | som | vol | pan | o que acontece |
|---|---|---|---|---|
| 0,00 | ambiente/casa_dia | 0 | 0 | fundo da casa |
| 0,00 | musica/ep001 | 0 | 0 | trilha alegre |
| 0,20 | impacto/crunch | -6 | 0 | Pudim morde o cabo |
| 1,10 | musica/parar | — | — | a música para de repente |
| 1,30 | tela/erro_baixo | -10 | 0 | a luz do roteador fica vermelha |
| 1,50 | objetos/erro_jogo | -12 | 0,3 | a tela do Pipo congela |
| 2,60 | voz/pipo "NOOO!" | grito | 0,3 | Pipo grita |
| 4,00 | movimento/whoosh_curto | -14 | -0,4 | corte para a Kika |
| 4,20 | ambiente/vento_leve | -6 | 0 | Kika de pé na cama com o celular |
| 5,10 | voz/kika "..." | 0 | -0,4 | 3 bipes retos |

---

## 5. Voz melódica que não cansa

A voz em bipes é a parte que mais pode irritar. Regras:

1. **No máximo 6 palavras por balão**, e no máximo **2,5 s de bipes seguidos**. Mais que isso, quebrar em dois balões.
2. **Um bipe a cada 2 letras** (`every = 2`). Um bipe por letra só na Zuzu e nos gritos.
3. **Som macio:** filtro que corta os agudos acima de 5 kHz (onda quadrada pura é estridente) e um eco curto de sala.
4. **Variação:** cada voz tem 4 amostras sorteadas, e a altura varia até 3 % (`jitter`). Nunca o mesmo bipe idêntico em
   sequência.
5. **Pausa de 0,25 s** entre a fala de um personagem e a do próximo. Ninguém fala por cima de ninguém, a não ser na briga
   de propósito.
6. **Só fala quem está na tela** (ou quem acabou de sair, com a voz um pouco mais baixa).
7. **Nada de bipe em cima de impacto:** a voz para 0,1 s antes do "tum" e volta depois.
8. **Os modos grito e brava são raros:** no máximo 2 vezes por episódio, no pico.
9. **Risada** = a voz do personagem com a frase "ha ha ha" e `melody` alta (a frase sobe), mais curta que uma fala.
10. **Teste do cansaço:** se, ouvindo o episódio 3 vezes seguidas, a voz de alguém incomodar, abaixar 2 dB e aumentar o
    `every` desse personagem.

Os bipes dos vídeos são **gerados por nós** (onda quadrada, triangular, senoide e dente de serra, filtradas), não os sons
da loja do Roblox que os jogos usam.

---

## 6. Animação de verdade

### Proibido

- Personagem controlado pelo teclado (WASD) com a câmera atrás.
- Andar "deslizando" (o pé escorrega no chão porque a velocidade não bate com a animação).
- Animação padrão do Roblox (andar e pular de jogador) como atuação principal.
- Câmera solta na mão do jogador.

### Como se faz

| Ferramenta | Para quê | Custo |
|---|---|---|
| **Moon Animator 2** (loja do Roblox, de xSIXx) | Animar personagens, câmera, luz e objetos numa linha do tempo, quadro a quadro, dentro do Studio. É o que a busca do YouTube sugere nos vídeos do @Mashles27 ("moon animator tutorial") | pago em Robux (cópia legítima, nunca a pirata) |
| **Editor de Animação do Roblox** | Animações de corpo simples (andar, apontar, sentar) | grátis, já vem no Studio |
| **Blender + o plugin do Cautioned** | Cenas complexas (luta de anime, perseguição), com mais controle | grátis |
| **Nosso diretor de cena em Luau** | Lê o episódio JSON e, em cada tempo, posiciona o elenco, toca a animação, troca o rosto, move a câmera (CutsceneService), treme a câmera (RbxCameraShaker), mexe as molas (spr) e mostra o balão | código nosso |

**Princípios de animação** (valem para todo personagem):
- **Antecipação:** antes de correr, o corpo vai um pouco para trás (4 a 6 quadros).
- **Exagero:** o susto é um pulo de meio corpo, não um passo atrás.
- **Estica e encolhe:** o bloco do corpo encolhe ao aterrissar e estica no pulo (2 a 4 quadros, 10 a 15 %).
- **Continuação:** pompom, capa, bigode, orelhas e lenço do Pudim continuam se mexendo depois que o corpo para (molas `spr`).
- **Pausa na pose:** toda pose importante fica parada de 6 a 12 quadros, para dar tempo de ler.
- **Arcos:** braço e cabeça se movem em curva, nunca em linha reta.
- **Respiração e piscada:** personagem parado nunca fica congelado (respira a cada 3 s, pisca a cada 2 a 5 s).

**Andar de cada personagem** (dá identidade, como a voz):

| Personagem | Andar | Ritmo dos passos |
|---|---|---|
| Pipo | animado, braços soltos | 2 passos/s |
| Zuzu | pulando, as botas batem | 2,6 passos/s |
| Kika | arrastado, olhando o celular | 1,6 passos/s |
| Bea | rápido e firme | 2,3 passos/s |
| Beto | lento, barriga para a frente | 1,5 passos/s |
| Vô Tito | pesado, com pose de herói | 1,4 passos/s |
| Vó Lili | miúdo e rápido (surpreendentemente rápido) | 2,8 passos/s |
| Pudim | trote redondo, quica | 4 patas, 3 contatos/s |

**Biblioteca de animações (primeira leva):** parado (respirando), andar, correr, correr de desenho, ponta dos pés, pular,
aterrissar, escorregar e cair, sentar, levantar, deitar, dormir, apontar, dar de ombros, mão na testa, chorar, rir,
comemorar, pulo de susto, se esconder, perseguir, carregar poder, pose de herói, lançar o chinelo, tricotar, mexer no
celular. Cada uma com marcadores de som (`Pe_E`, `Pe_D`, `Aterrissa`, `Impacto`, `Palma`).

---

## 7. Lista de conferência do som (antes de publicar)

- [ ] Todo passo visível tem som, e no chão certo (grama soa como grama).
- [ ] Toda porta, objeto, tombo e impacto tem som, no quadro certo.
- [ ] Nenhum som repetido idêntico duas vezes seguidas.
- [ ] O ambiente nunca cai a zero sem querer.
- [ ] As vozes respeitam a seção 5 (no máximo 2,5 s seguidos, pausa entre falas, nada em cima de impacto).
- [ ] Silêncio antes do impacto principal.
- [ ] Volume final entre -15 e -13 LUFS e pico real abaixo de -1 dBTP.
- [ ] Cada arquivo de som usado está no `LICENCAS.md` com a origem.
- [ ] Ouvido no alto-falante do celular e no fone.

---

## 8. Próximas etapas

1. Montar a biblioteca: baixar os pacotes Kenney (CC0) e conferir a licença do Sonniss do ano; gerar os sons de desenho e
   os bipes por script.
2. Comprar o Moon Animator 2 (decisão do dono) ou definir o Blender como ferramenta principal.
3. Escrever o diretor de cena em Luau, que lê o episódio JSON.
4. Escrever o `montar_short.py`: claquete, sons do JSON, passos calculados das animações, volumes da seção 3.
5. Com a autorização do dono, baixar o áudio de 3 vídeos de referência para medir o volume e contar os efeitos por segundo.
