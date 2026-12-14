# Câmera, efeitos e gravação vertical

Como filmar os shorts: ângulos, movimentos de câmera, tremores, impactos, efeitos visuais (VFX) e a gravação em pé (9:16)
sem perder qualidade. Complementa o [04-sonoplastia-e-animacao.md](04-sonoplastia-e-animacao.md), que cuida do som e da
atuação. Revisão feita em 14/12/2026.

---

## 1. Por que gravar de outro jeito

Os anúncios dos jogos eram gravados **deitados** (1920×1080), com o OBS em qualidade "Small", e a montagem recortava a parte
do meio para o vídeo em pé, com fundo desfocado. Isso serve para anúncio, não para animação, que ocupa a tela inteira.
O que veio dos jogos e continua valendo: tremor com limite, fundo desfocado, e cada ação disparando efeito, som e tremor
juntos.

**O problema da qualidade:** para tirar um vídeo em pé de uma gravação deitada de 1920×1080, sobra uma faixa de só
**608×1080 pixels**. Esticada até 1080×1920, ela fica **1,8 vez maior** que o original, e o vídeo fica borrado. Somado à
qualidade "Small" do OBS e à compressão do TikTok, o resultado fica visivelmente pior que o das referências.

---

## 2. O que as referências fazem (pelos quadros)

Folhas de quadros revistas: @v1tin (vídeo de 148 s) e @YourNoobDude (vídeo de 20 s).

- **São filmados em pé de verdade.** O personagem preenche a altura da tela, nada é recortado de um vídeo deitado e não há
  faixas desfocadas.
- **Ângulos variados a cada 1 a 2 s:**
  - close no rosto, ocupando metade da tela;
  - de baixo para cima (o personagem fica grande);
  - de cima para baixo (pequeno, derrotado);
  - por cima do ombro;
  - detalhe de objeto: calendário, bolo, frasco;
  - plano aberto da rua, para dizer onde a cena se passa.
- **Lente grande-angular colada no rosto** (@YourNoobDude): o rosto e as mãos ficam enormes e deformados, de propósito
  (cômico).
- **Câmera inclinada** (horizonte torto) nos momentos de caos.
- **Efeitos de tela inteira** (@YourNoobDude):
  - fundo de raios brilhantes atrás do personagem no momento de "glória";
  - borrão de movimento nos gestos rápidos;
  - tela verde inteira (o cheiro) e clarão amarelo e branco (a explosão) no final.
- **Brilho e luz** (@v1tin): bola rosa brilhante (o coração), fundo desfocado nos closes e cor da cena mudando com a hora
  (dia quente, noite roxa e vermelha).
**Estudo de 14/12/2026 com os 4 canais** (o vídeo mais visto de cada um, quadro a quadro; o movimento do corpo está no
[04-sonoplastia-e-animacao.md](04-sonoplastia-e-animacao.md), seção 6):
- **Câmera baixa, quase no chão**, é o ângulo mais comum nos quatro canais. De cima para baixo, só na derrota.
- **Objeto enorme em primeiro plano** com lente grande-angular: o cachorro, a pizza, a mão do personagem em ponto de vista,
  o pé chutando a câmera. A cena acontece atrás dele.
- **Câmera na mão seguindo a corrida**, baixa e inclinada (YourNoobDude).
- **Aproximação lenta durante a pose segurada:** a câmera avança enquanto o personagem grita parado (StreenMann).
- **Transição por clarão:** 2 a 3 quadros brancos ou ciano entre dois planos, no lugar do corte seco, no momento do golpe
  (YourNoobDude e StreenMann).
- **Objeto acerta a câmera:** o prato voa girando, bate na lente e a imagem borra antes do corte.
- **Ombro e close alternados** nas conversas do v1tin, com movimento lento de câmera.

**Efeitos vistos no estudo:**
- **Aura de energia azul** subindo em volta do personagem na birra, por 1 a 1,5 s, com a câmera parada ou avançando
  devagar (StreenMann): ParticleEmitter + Beam no Studio.
- **Fundo vermelho radial** atrás do personagem na raiva (StreenMann): na montagem.
- **Mundo sem cor e personagens coloridos** (StreenMann): ColorCorrection com pouca saturação e os personagens destacados.
  Testar antes de usar, porque pode apagar a casa toda.
- **Nuvem branca de brilho** quando algo aparece ou some (v1tin): ParticleEmitter.
- **Faíscas de impacto** e **borrão de movimento** nos golpes.

- **Legendas:**
  - a frase do vídeo fica fixa no alto, branca com uma palavra em vermelho (@YourNoobDude e @StreenMann);
  - as falas vêm entre aspas, na parte de baixo, em ciano;
  - no @v1tin, uma palavra por vez, no meio da tela.

---

## 3. Gravar em pé sem perder qualidade

### A máquina de gravação

PC com RTX 3060 de 12 GB, Core i5 de 11ª geração, 16 GB de memória e SSD NVMe de 1 TB. Monitores: KBZ Full HD de 180 Hz
(principal) e LG Full HD de 75 Hz (secundário). **Não é preciso virar nenhum deles.**

### O jeito recomendado: um monitor virtual em pé, em 4K

O Windows ganha uma terceira tela que **não existe fisicamente**, em pé, com 2160×3840 pixels a 60 Hz. O Studio roda nela
e o OBS grava dela. A imagem sai com o **dobro** do tamanho final. Reduzida para 1080×1920 na montagem, fica mais nítida que
uma gravação nativa em 1080: o serrilhado das bordas some, porque o Roblox suaviza pouco as bordas sozinho.

| Item | Por quê |
|---|---|
| **Virtual Display Driver** ([VirtualDrivers/Virtual-Display-Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver)): 10,9 mil estrelas, criado em 2023, licença MIT, driver **assinado**, atualizado em 03/12/2026 | Cria a tela virtual com a resolução que quisermos. O próprio projeto cita o OBS como uso |
| Resolução **2160×3840 a 60 Hz**, orientação retrato | 60 Hz é o mesmo ritmo da gravação: cada quadro do Studio cai num quadro do vídeo, sem tranco. Os 180 Hz do monitor principal não importam |
| Placa de vídeo da tela virtual: a **RTX 3060** (aba GPU do programa de controle) | O Studio desenha na placa forte |

**Passo a passo no PC de gravação** (quem faz é você: instalar um driver pede permissão de administrador):
1. Baixar o instalador oficial na página de versões do projeto ("VirtualDriverControl", versão 26.12.3) e instalar.
2. No Virtual Driver Control: 1 tela virtual, resolução personalizada 2160×3840, 60 Hz, placa RTX 3060.
3. Em Configurações do Windows → Tela: a nova tela fica **à direita** do monitor principal, em escala de **100 %**.
4. Rodar `obs\instalar-shorts-vertical.ps1`, com o OBS fechado. Ele cria o perfil e as cenas "Shorts Vertical" e um
   atalho na área de trabalho, sem mexer nos outros perfis.
5. Levar o Studio para a tela virtual: clicar nele e apertar **Win+Shift+→**, depois maximizar.
6. **Tirar os painéis da tela virtual:** arrastar o Explorer, as Propriedades e a Saída para o monitor KBZ. Na tela virtual
   fica só a área do jogo (com a barra de cima).
7. Para ver a tela virtual, que não aparece em monitor nenhum, usar o OBS: botão direito na prévia → **Projetor em janela**,
   no monitor LG.

**A placa aguenta?** Desenhar em 2160×3840 é 4 vezes o trabalho do Full HD. Uma cena de casa com poucos personagens deve
rodar a 60 quadros na RTX 3060, mas **isso não foi testado**. Se o `conferir_gravacao.py` achar trancos, baixar a tela
virtual um degrau:

| Degrau | Tela virtual | Redução até 1080×1920 |
|---|---|---|
| 1 (padrão) | 2160×3840 | 2 vezes |
| 2 | 1620×2880 | 1,5 vez |
| 3 | 1440×2560 | 1,33 vez |

O perfil do OBS acompanha: em Configurações → Vídeo, a resolução base e a de saída ficam iguais à da tela virtual.

### Plano B, sem instalar nada: DSR da NVIDIA

No Painel de Controle da NVIDIA → Configurações 3D → **Fatores DSR 4,00x**, o monitor KBZ passa a aceitar 3840×2160 (o
Windows desenha em 4K e reduz para a tela). Com o Windows nessa resolução, uma janela do Studio **em pé** de cerca de
1200×2100 cabe na tela. Funciona, mas tudo no monitor fica minúsculo enquanto grava, e a barra de tarefas e a do Studio
comem altura. Por isso é só o plano B.

**Virar o monitor não é necessário.** Dá 1080×1920 sem sobra nenhuma: fica pior que as duas opções acima.

### A claquete faz o recorte sozinha

Em toda tomada, o diretor de cena começa com a **claquete** (`studio/Claquete.luau`): a área do jogo fica toda
branca por 6 quadros. O script `montagem/conferir_gravacao.py`:
- acha esse quadro branco: ele é o **tempo zero** do episódio, onde o som se alinha;
- mede o retângulo branco: é exatamente a área do jogo, sem a barra do Studio, e vira o **recorte 9:16** da montagem. Ninguém
  mede recorte à mão;
- avisa se o recorte ficou menor que 1080×1920 (a imagem esticaria) e se houve **trancos** (quadro repetido no meio de um
  movimento);
- grava o resultado num `.json` que a montagem lê.

```
python montagem\conferir_gravacao.py Gravacoes\2026-12-20_15-00-00.mp4 --json ep001-tomada1.json
```

### Ajustes do Studio

- **Qualidade de imagem no máximo:** File → Studio Settings → Rendering → *Editor Quality Level* no nível 21, sem
  ajuste automático.
- **Iluminação "Future"** (a mais bonita do Roblox), com sombras. No Studio atual ela se chama Lighting → LightingStyle
  **Realistic** com **PrioritizeLightingQuality** marcado; o construtor do mapa já liga (guia 07, seção 5).
- **Esconder o que não é cena:**
  - grade, seleção e ícones de luz;
  - a interface do Roblox, com `SetCoreGuiEnabled(All, false)`;
  - testar gravar no modo **Run** (F8, sem jogador), que não mostra os botões do Roblox no canto.
- **O roteiro roda sozinho:** nada de teclado durante a tomada (a regra do WASD).

### Ajustes do OBS (perfil "Shorts Vertical", já pronto em `obs`)

| Item | Perfil antigo (anúncios dos jogos) | Perfil "Shorts Vertical" |
|---|---|---|
| Tela (base e saída) | 1920×1080 | **2160×3840**, igual à tela virtual, sem reduzir na gravação |
| Saída | Simples, qualidade "Small" | **Avançada: HEVC (H.265) pela NVENC, CQP 16, preset P7** (quase sem perda) |
| Formato | MP4 híbrido | MP4 híbrido no OBS 30.2 ou mais novo; MKV nos antigos (o instalador escolhe). Nos dois, o arquivo não se perde se o OBS travar |
| Quadros | 60 | 60 |
| Áudio | do jogo | **nenhum** (o som entra na montagem, 04-sonoplastia, seção 4) |
| Cena | recorte medido à mão | janela inteira do Studio, pixel por pixel; o recorte vem da claquete |

**Espaço em disco:** nessa qualidade, um minuto gravado ocupa perto de 1 GB (estimativa). O SSD de 1 TB comporta centenas de
tomadas; apagar as gravações depois de montar e conferir o vídeo final.

**Gravar em 4K tem mais uma vantagem:** na montagem dá para aproximar até 2 vezes (zoom de golpe, close digital) sem perder
nitidez.

### Montagem e publicação

- Recorte da claquete e redução com `lanczos` até **1080×1920, 60 fps**, com o encode que já usamos (`libx264 -crf 16`, `-preset slow`).
- Nitidez leve no fim (`unsharp` fraco), porque as plataformas suavizam a imagem ao comprimir.
- Na hora de publicar, ativar a opção de envio em alta qualidade (o TikTok tem "Permitir envio em alta qualidade").

### Conferir se não perdeu quadro

- No OBS, a contagem de quadros pulados deve ser **0** (menu Exibir → Estatísticas).
- O `conferir_gravacao.py` aponta cada tranco pelo segundo. Tranco é refazer a tomada ou baixar um degrau da tela virtual.
- A folha de miniaturas continua sendo a conferência visual de cada vídeo ([06-montagem-e-mixagem.md](06-montagem-e-mixagem.md), seção 4).

---

## 4. Enquadrar para o celular

### Área segura

A interface do TikTok, do Reels e do Shorts cobre partes da tela: nome e legenda embaixo, botões à direita e a busca no
alto. Na tela de 1080×1920 (valores aproximados, conferir em cada plataforma):

- **não usar** os 250 px de cima, os 420 px de baixo e os 140 px da direita;
- **rosto e texto** ficam no miolo: de x 60 a 940 e de y 250 a 1500;
- o **título fixo** fica logo abaixo dos 250 px de cima.

### Lente (campo de visão)

No Roblox, o `FieldOfView` mede o ângulo **de cima a baixo**. Em pé, a imagem é estreita: a 70 graus de altura, ela
mostra só uns 42 graus de largura.

| Uso | Campo de visão |
|---|---|
| Normal (conversa, plano médio) | 50 a 60 |
| Plano aberto (onde estamos) | 70 |
| Grande-angular cômica, colada no rosto (@YourNoobDude) | 90 a 110 |
| "Teleobjetiva" (fundo grande, comédia de reação) | 20 a 30 |

### Composição

- **Um personagem por quadro em pé** quase sempre. Dois personagens? Um na frente e outro atrás, em profundidade, nunca
  lado a lado bem pequenos.
- **Olhos no terço de cima.** O corpo pode ser cortado, o rosto não.

---

## 5. Os planos

| Plano | Quando usar | Quanto dura |
|---|---|---|
| **Aberto** | primeira cena num lugar novo | 1 a 1,5 s |
| **Médio** (da cintura para cima) | ação e conversa | 1,5 a 3 s |
| **Close** (rosto em metade da tela) | toda reação e troca de rosto | 0,8 a 2 s |
| **Close extremo, grande-angular** | susto, piada, "olha isso" | 0,5 a 1 s |
| **De baixo para cima** | herói, vilão, mãe brava, o chinelo | 1 a 2 s |
| **De cima para baixo** | derrota, culpa, personagem pequeno | 1 a 2 s |
| **Por cima do ombro** | conversa, um olhando o outro | 1,5 a 2,5 s |
| **Detalhe** (objeto) | a pista: o cabo mordido, o calendário, a última fatia | 0,8 a 1,5 s |
| **Ponto de vista** (o que o personagem vê) | "POV", revelação | 1 a 2 s |

**Regra das 180 graus:** numa conversa, a câmera fica sempre do mesmo lado da linha entre os dois personagens, senão eles
parecem trocar de lugar.

---

## 6. Movimentos e efeitos de câmera

| Efeito | Como | Valores de partida |
|---|---|---|
| **Corte seco** | troca de plano no quadro | o padrão (a cada 1 a 2 s) |
| **Aproximação lenta** | a câmera avança devagar | 5 % a 10 % durante o plano |
| **Zoom de golpe** | o campo de visão fecha de repente na reação | 6 a 8 quadros, de 60 para 30 graus |
| **Chicote** (giro rápido para o lado) | a câmera gira e corta no meio do giro | 6 quadros, com borrão de movimento |
| **Câmera inclinada** | horizonte torto | 8 a 15 graus, só no caos |
| **Travelling** | a câmera percorre uma curva | CutsceneService (curvas Bézier) |
| **Câmera lenta** | a animação mais lenta (`AdjustSpeed`) e as partículas também (`TimeScale`) | velocidade 0,25 a 0,4, no máximo 1,5 s |
| **Pausa no impacto** | a imagem para por um instante no golpe | 3 a 5 quadros parados |
| **Congelar a imagem** | a imagem para e um texto aparece | na montagem, 0,6 a 1,2 s |

### Tremores (RbxCameraShaker, licença MIT)

| Tipo | Uso | Força e tempo |
|---|---|---|
| **Pancada** | tombo, porta batendo, chinelo | 1,5 a 3 graus, 0,15 a 0,3 s |
| **Explosão** | poder, susto grande | 4 a 6 graus, 0,4 a 0,6 s, com giro leve |
| **Terremoto** | ameaça chegando, vovô contando história épica | 0,5 a 1 grau, contínuo |
| **Mão** (câmera "na mão") | cenas de tensão e de medo | 0,2 a 0,4 grau, contínuo |

Em jogo, a regra é nunca girar a câmera (para ninguém enjoar). **Nos shorts, o giro de até 3 graus é permitido**, porque
é curto e faz parte da piada. **No máximo 4 tremores fortes por minuto**; mais que isso cansa.

---

## 7. Efeitos visuais (VFX)

**A regra de onde fazer cada efeito:**
- **No Studio**, o que toca o mundo 3D: poeira no pé, faíscas, lágrimas, confete, brilho no objeto.
- **Na montagem**, o que é da tela inteira: clarão, linhas de velocidade, fundo de raios, quadro de impacto, legendas. Assim
  dá para ajustar sem gravar de novo.

### No Studio

| Efeito | Peça do Roblox | Quando |
|---|---|---|
| Poeira (pulo, aterrissagem, freada, tombo) | ParticleEmitter | todo pouso e toda corrida de desenho |
| Estrelinhas de impacto, gotas de suor, lágrimas em cascata, ponto de interrogação, coraçõezinhos | ParticleEmitter com imagens prontas da loja | reações |
| Confete e serpentina | ParticleEmitter | comemoração |
| Aura de poder | ParticleEmitter + Beam + Highlight | imaginação, "modo épico" |
| Brilho (a bola rosa do @v1tin, o objeto mágico) | PointLight + Bloom | objeto importante |
| Cor da hora (dia quente, noite roxa) | ColorCorrection + Atmosphere | troca de cena (03-roteiros, mecanismo 4) |
| Fundo desfocado no close | DepthOfField | todo close |
| Clarão rápido | ColorCorrection (`Brightness`) | só se precisar acontecer junto do 3D |

**Peças prontas:** as imagens das partículas vêm da loja do Roblox, como as roupas.

### Na montagem (por script)

| Efeito | Quando |
|---|---|
| **Clarão** (branco ou da cor do momento, como a tela verde do @YourNoobDude) | explosão, revelação, transformação |
| **Linhas de velocidade** (estilo anime, convergindo para o centro) | corrida, choque, "olha isso" |
| **Fundo de raios** atrás do personagem | glória, vitória |
| **Quadro de impacto** (2 quadros de alto contraste ou negativo) | o golpe principal do episódio |
| **Borrão de movimento** | chicote e gestos rápidos |
| **Legendas e título fixo** | sempre (03-roteiros, seção 4) |

### Segurança para crianças

- **No máximo 3 clarões por segundo**, nunca vermelho forte piscando (risco para quem tem epilepsia fotossensível).
- Clarão de tela inteira dura de 4 a 10 quadros, nunca seguidos.

### Imagem e som juntos

Cada efeito do roteiro tem o seu som, no mesmo tempo, na lista de eventos do episódio (04-sonoplastia, seção 4):

```json
{ "t": 12.40, "fx": "poeira_aterrissa", "som": "impacto/pof", "tremor": "pancada" }
```

---

## 8. O que falta fazer (só com autorização; nada foi montado)

| # | O que | Onde | Por quê |
|---|---|---|---|
| 1 | ~~Perfil e cenas do OBS "Shorts Vertical"~~ **feito** | `obs` | — |
| 2 | Instalar a tela virtual no PC de gravação (seção 3) | o dono, no PC da RTX 3060 | instalar driver pede administrador |
| 3 | Diretor de cena em Luau, que lê o JSON do episódio: posição, animação, rosto, câmera, tremor e efeito em cada tempo | jogo de gravação | substitui as teclas da câmera de trailer |
| 4 | Câmera vertical com os planos da seção 5 e os movimentos da seção 6 (CutsceneService, RbxCameraShaker, spr) | jogo de gravação | — |
| 5 | Biblioteca de efeitos do Studio (seção 7), com peças prontas da loja | jogo de gravação | — |
| 6 | `montar_short.py`: lê o `.json` do `conferir_gravacao.py` (claquete, recorte e trancos: **feito**), põe efeitos de tela, legendas, som do JSON e nitidez | `montagem/` | o fluxo completo está no [08-fluxo-gravacao-e-edicao.md](08-fluxo-gravacao-e-edicao.md) |
| 7 | Piloto de 15 s do EP001 com tudo isso, comparado com as referências | — | provar a qualidade antes de produzir em série |

**Não verificado:**
- nada disto rodou no PC de gravação: a tela virtual, o perfil do OBS (os nomes das opções do encoder variam entre versões do
  OBS: conferir na tela na primeira vez) e a claquete no Studio;
- se a RTX 3060 mantém 60 quadros em 2160×3840 com a iluminação "Future";
- o `conferir_gravacao.py` foi testado só com imagens de teste: este computador não tem FFmpeg nem vídeo gravado;
- se o modo Run do Studio deixa a câmera ser controlada por script do jeito que a gravação precisa;
- as medidas exatas da área segura em cada plataforma.
