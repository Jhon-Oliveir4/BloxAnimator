# TASKS — registro do trabalho do BloxAnimator

O mais recente fica no topo. Cada entrada traz o pedido, o que foi feito, como foi verificado e o que ficou pendente.

---

## 14/12/2026 — Mapa com objetos 3D de verdade, acabamento e luz caprichada

**Pedido:**
- O mapa deve ter objetos 3D de verdade, que já existem no Roblox, como foi feito no rea-devtest.
- O ambiente deve ser bonito, com atenção aos pequenos detalhes, e a iluminação conta muito.

**Como o rea-devtest faz (estudado antes de mudar):**
- O `PropLibrary.luau` carrega peças do "Synty City Pack", publicado pela conta Roblox, pelo número.
- Ele limpa os scripts e as peças que mexem e encaixa cada uma no tamanho certo.
- Aceita também um modelo escolhido pelo dono em ServerStorage.
- O `LightingSetup.luau` guarda a luz aprovada depois de duas rodadas ("nem fraca, nem forte").
- O Chaos Racing tem a lista de modelos clássicos da conta Roblox (árvores, pedra, flores, tocha, poço).

**O que foi feito em `studio/ConstruirMapa.luau`:**
- **Objetos:**
  - Novo `Mobiliar()`: carrega os modelos da conta Roblox, limpa, encaixa sem deformar e reveza as variações.
  - A ordem de preferência: o modelo do dono em `ServerStorage.BloxAnimator_Modelos.<Tipo>`, depois o da conta Roblox,
    depois a caixa azul com o texto de busca.
  - São **112 lugares**: **80 já com modelo 3D**, entre árvores, postes, bancos, lixeiras, vasos, floreiras, guarda-sol,
    mesas e cadeiras, carros, prédios ao longe, pedras, flores, tochas e poço.
  - Ficam **32 caixas azuis**, para os tipos sem modelo conferido: sofá, camas, geladeira, carteiras e outros.
  - Corrigido o carro, que estava atravessado na rua.
- **Detalhes, feitos com blocos:**
  - janelas com vidro, moldura, peitoril e travessa;
  - batentes e rodapé;
  - telhado de duas águas com beiral, cumeeira e oitões;
  - na casa: degrau e marquise na porta, canteiros, entrada da garagem e varanda;
  - guias na rua e prédios ao longe;
  - na escola: beiral, marquise, faixa no corredor e quadra pintada.
- **Luz:**
  - O dia usa os números aprovados no rea-devtest.
  - O céu tem sol, estrelas, nuvens e raios de sol suaves.
  - Os climas acendem e apagam as luzes dos cômodos, dos postes, da arandela e das tochas.
  - O estúdio ganhou uma luz de contorno.
- `docs/07-mapa-de-animacao.md` foi reescrito nas seções 4 a 6.

**Também nesta rodada:**
- O repositório foi renomeado no GitHub para **BloxAnimator**, com a descrição nova.
- A cópia local já aponta para o endereço novo.

**Verificado:**
- todo lugar tem um tipo que existe no catálogo;
- blocos e parênteses do Luau estão equilibrados;
- conferidos à mão: as posições (nada atravessa parede nem fica no meio da rua), a direção dos bancos e das cadeiras e a
  conta do telhado.

**Não verificado:**
- o mapa não rodou no Studio;
- não se sabe se os modelos carregam pela Command Bar;
- não se conferiu a frente de cada modelo nem o lado do telhado.

---

## 14/12/2026 — Limpeza: o repositório vira o BloxAnimator, e o mapa de animação

**Pedido:**
- Limpar o resíduo do começo do repositório e o código que não serve mais.
- Tirar tudo dos outros jogos (FASTFOOD e Chaos Racing) e focar em animações curtas; propaganda pode, mas não é o foco.
- Trocar o nome para algo como "bloxanimator".
- Deixar pronto um código que cria, no Roblox Studio, um mapa só para animações.
- As configurações atuais (perfil "Shorts Vertical", claquete, conferência e guias de animação) são as principais e ficam.

**O que foi feito:**
- **Saiu:**
  - a pasta FASTFOOD inteira: vozes, efeitos, roteiro, scripts `montar_v2`, `montar_v3`, `montar_trailer`,
    `gerar_vozes`, `compor_trilha` e o projeto antigo do DaVinci;
  - o guia do Chaos Racing e o perfil, as cenas e os scripts do OBS do Chaos Racing;
  - a configuração do DaVinci do Chaos Racing e o `LEIA-ME.md`;
  - os guias antigos 01, 02, 05, 06 e 07 (fluxo de anúncios, gravação do jogo, histórico do FASTFOOD, mapa das gravações,
    direitos dos anúncios).
  - Tudo continua no histórico do Git, se um dia for preciso.
- **Ficou, só mudando de pasta e sem mudar o conteúdo:**
  - `obs/` (perfil, cenas e instalador "Shorts Vertical");
  - `studio/Claquete.luau`;
  - `montagem/conferir_gravacao.py`.
- **Guias renumerados na ordem do fluxo:** 01 referências e formato, 02 elenco, 03 roteiros, 04 sonoplastia e animação,
  05 câmera, efeitos e gravação, 06 montagem e mixagem, 07 mapa de animação. As ligações e menções foram corrigidas, e as
  menções aos jogos saíram.
- **Os antigos 03 e 04 viraram o `06-montagem-e-mixagem.md`:** ficaram só as receitas de FFmpeg e de mixagem que valem
  para os shorts.
- **`studio/ConstruirMapa.luau`**, conforme a regra de fazer por código só blocos e chão:
  - **Bairro:** casa dos Tuti em 2 andares com escada, quintal com cerca, rua com faixas.
  - **Escola:** sala com lousa, corredor, refeitório e pátio.
  - **Mundo da imaginação:** ilha flutuante.
  - **Estúdio:** fundo infinito curvo.
  - **Bastidor:** onde o avatar nasce no Play.
  - **Marcas:** 19 de câmera e 18 de ator.
  - **Lugares:** 41 caixas, uma para cada móvel da loja, com o texto de busca (na rodada seguinte, 112 lugares com
    objetos 3D da loja).
  - **Climas:** 5 (dia quente, madrugada azul, noite roxa, imaginação e estúdio), com luz contida.
  - **Ao rodar de novo:** reconstrói só a própria pasta e nunca apaga a dos móveis.
- `docs/07-mapa-de-animacao.md`, `README.md` novo e `.gitignore` novo.

**Verificado:**
- todas as ligações entre os documentos existem;
- não sobrou menção a FASTFOOD, Chaos Racing, `rea-devtest` nem aos scripts apagados;
- os 4 arquivos atuais mudaram só de pasta;
- as contas de geometria do mapa foram revisadas à mão: portas, janelas, escada, curva do estúdio e distância entre os
  cenários.

**Não verificado:** o `ConstruirMapa.luau` não rodou no Studio, e este computador não tem ferramenta de checagem de Luau.

---

## 14/12/2026 — Gravação em pé com a melhor qualidade, sem virar o monitor

**Pedido:** é preciso virar o monitor? Achar um jeito melhor de gravar com a melhor qualidade e implementar. Máquina de
gravação: RTX 3060 de 12 GB, Core i5 de 11ª geração, 16 GB, SSD NVMe de 1 TB, monitores KBZ Full HD 180 Hz e LG Full HD 75 Hz.
Este computador (SST-0275) só prepara os arquivos; tudo vai para o PC de gravação.

**O que foi feito:**
- Solução escolhida: um **monitor virtual em pé, 2160×3840 a 60 Hz** (Virtual Display Driver: 10,9 mil estrelas, MIT,
  assinado, desde 2023). O Studio desenha com o dobro do tamanho final e a redução deixa a imagem mais nítida. Plano B sem
  instalar nada: DSR 4,00x da NVIDIA. Virar o monitor ficou descartado (daria 1080×1920 sem sobra).
- `_Config-OBS/Perfil - Shorts Vertical` (2160×3840, 60 quadros, HEVC NVENC CQP 16, preset P7, sem áudio),
  `_Config-OBS/Cenas - Shorts Vertical.json` (janela inteira do Studio, pixel por pixel) e
  `_Config-OBS/instalar-shorts-vertical.ps1` (instala sem mexer no perfil do Chaos Racing e escolhe o encoder pela versão
  do OBS).
- `Shorts/studio/Claquete.luau`: 6 quadros brancos no começo de cada tomada.
- `Shorts/scripts/conferir_gravacao.py`: acha a claquete (tempo zero), mede a área do jogo e calcula o recorte 9:16, avisa se
  a imagem ficaria menor que 1080×1920 e aponta trancos; grava um `.json` para a montagem.
- Guia 12, seção 3, reescrita com o passo a passo para esse PC.

**Verificado:**
- o instalador rodou numa pasta de teste e gerou o perfil e as cenas certos;
- os arquivos JSON são válidos;
- as contas do `conferir_gravacao.py` passaram nos testes com imagens sintéticas: caixa branca com barra e ícone, recortes
  9:16, tranco no meio do movimento contra pose parada.

**Não verificado:**
- nada rodou no PC de gravação: tela virtual, OBS de verdade e claquete no Studio;
- se a RTX 3060 mantém 60 quadros em 2160×3840;
- o script com vídeo de verdade, porque este computador não tem FFmpeg.

---

## 14/12/2026 — Câmera, efeitos e gravação vertical (guia 12)

**Pedido:** rever animação, ângulos, efeitos e tremores de câmera, impacto, efeitos visuais e sonoros, e como gravar sem
perder qualidade, sempre em pé (9:16). Ver como está hoje e o que melhorar.

**O que foi feito:**
- Revisão do que existe: o perfil do OBS grava deitado (1920×1080) com qualidade "Small"; recortar um vídeo em pé dessa
  gravação deixa só 608×1080 pixels, esticados 1,8 vez. A câmera de trailer (rea-devtest) é por tecla e deitada. O tremor e
  os efeitos do Chaos Racing servem de modelo.
- As folhas de quadros do @v1tin e do @YourNoobDude foram revistas: filmagem em pé de verdade, ângulo novo a cada 1 a 2 s,
  grande-angular no rosto, câmera inclinada, clarões de tela inteira, fundo de raios, brilho e cor por hora do dia.
- `docs/12-camera-efeitos-e-gravacao-vertical.md`:
  - gravação com um monitor em pé;
  - ajustes do Studio e um perfil novo do OBS (1080×1920, CQP 16, áudio mudo);
  - área segura do celular e campo de visão por tipo de plano;
  - 9 planos, movimentos de câmera, 4 tipos de tremor;
  - efeitos no Studio e na montagem, com limite de clarões para crianças;
  - a lista do que falta fazer.

**Não verificado:** o monitor do computador de gravação; o controle de câmera no modo Run do Studio; as medidas exatas da
área segura de cada plataforma. Nenhum valor foi testado no Studio. **Nada foi montado** (pedido do dono).

---

## 14/12/2026 — Skins do elenco: rostos e roupas da loja do Roblox (pausado)

**Pedido:**
- Montar as skins com peças prontas da loja do Roblox (roupas, cabelos e modelos 3D), para gastar menos tempo e tokens.
- Os rostos também devem vir da loja. Podem ser pagos em Robux, porque o uso é só para animação. Se um rosto não for
  encontrado, fazer um igual por script e salvar os arquivos.
- O corpo fica fixo e só o rosto troca, como nas referências.

**O que foi feito:**
- A preferência ficou registrada para as próximas conversas.
- A busca de rostos começou pela API pública do catálogo:
  - o filtro antigo por "Rostos" não funciona mais;
  - a busca por palavra só dentro dos itens da conta Roblox trouxe roupas e cabelos, nenhum rosto.
- Foi encontrado o código da categoria "Face" no menu da loja (subcategoria 21), que permite listar os rostos na próxima
  tentativa.

**Pausado:** o computador atual bloqueia o site do Roblox. A página da loja não abriu no Chrome, e o dono pediu para não
entrar no Roblox agora. **Nada foi montado**, também a pedido dele.

**Pendente (em outro computador):**
1. Listar os rostos da loja na categoria "Face" e escolher, para cada personagem, os 10 do kit de expressões
   (09-elenco.md, seção 3).
2. Fazer por script os rostos que faltarem e salvar as imagens no repositório.
3. Escolher roupas, cabelos e peças-assinatura prontas da loja, e registrar os números (ids) de cada peça no elenco.
4. Fazer uma folha visual com o elenco montado para o dono aprovar.

---

## 14/12/2026 — Perguntas antes de montar (respondidas, sem mudança de arquivo)

- **Licença do Moon Animator:** o Moon Animator 2 é comprado na loja, e o que é animado com ele é nosso; não há licença
  sobre o vídeo. O cuidado era com o Moonlite, um código do GitHub sem licença. **Decisão do dono:** o repositório é
  privado e não será vendido nem entregue a ninguém, então o Moonlite pode ser usado.
- **Nível das referências:** a sonoplastia, a câmera, o ritmo e a troca de rosto devem chegar ao nível delas. A atuação do
  corpo ainda é incerta, porque nunca foi testada nesse nível. Proposta: um piloto de 15 s do EP001 comparado lado a lado
  com as referências, com nota do dono. **Ainda não autorizado** ("não monte nada ainda").
- **Onde fica cada parte:** a animação e a câmera ficam no Studio. **Todo o som** (música, efeitos, passos e bipes) fica
  fora, na montagem com Python e FFmpeg, por causa dos direitos e para cair no quadro exato. Na gravação, o som do jogo
  fica mudo.

---

## 14/12/2026 — Guia de sonoplastia e animação (PR #3, juntado)

**Pedido:** sons de passos, impacto, toque, risada, espanto, comemoração, susto, gritos, água, grama, ambiente, vento e
portas, cada um com volume e tempo corretos. Voz melódica que não canse. Animação de verdade, nunca um personagem andando
com WASD e a câmera atrás. Procurar repositórios bem avaliados no GitHub.

**O que foi feito:** `docs/11-sonoplastia-e-animacao.md`, com:
- os direitos do som: a loja do Roblox só vale dentro do Roblox; as fontes livres são Kenney (CC0), Sonniss, a Biblioteca
  de Áudio do YouTube, Pixabay (guardar a licença) e sons gerados por nós;
- uma biblioteca de efeitos em 17 categorias, com 4 a 8 variações cada;
- o volume de cada camada, com o final em -14 LUFS;
- um único relógio para imagem e som: episódio em JSON, marcadores de passo nas animações e claquete;
- 10 regras para a voz em bipes não cansar;
- animação: proibições, ferramentas, princípios, o andar de cada personagem e a primeira leva de 26 animações;
- os repositórios do GitHub avaliados, separados em usar, usar com cuidado e não usar. Nada foi instalado.

Ligações acrescentadas no README e no `10-roteiros.md`.

**Verificado:** todas as ligações entre os documentos existem (conferência por script).

**Não verificado:**
- o áudio dos vídeos de referência não foi ouvido (as miniaturas não têm som);
- a licença do pacote Sonniss deste ano não foi lida.

**Entrega:** commit `fecad9a`, PR #3 juntado ao main (`f185578`), com o consentimento do dono.

---

## 14/12/2026 — Elenco e roteiros (PR #2, juntado)

**Pedido:** roteiros de 1 minuto ou mais, com o mesmo impacto das referências: o que cada personagem faz, expressões, tempo
de tela, causa do impacto, começo, meio e fim, textos e bipes de cada personagem. Criar personagens no estilo validado, com
nomes curtos, memoráveis e originais. Regra fixa: **em toda etapa, verificar como as referências fazem.**

**O que foi feito:**
- `docs/09-elenco.md`: a Família Tuti (Pipo, Zuzu, Kika, Bea, Beto, Vô Tito, Vó Lili, Pudim, Duda e Prof. Nogueira), com
  papel, cor, peça-assinatura, kit de 10 rostos, perfil de voz e cenários fixos.
- `docs/10-roteiros.md`: a decupagem das referências, os 8 mecanismos de impacto, a estrutura de 1 minuto, o modelo de
  roteiro e 3 episódios completos (EP001 "Quando a internet cai", EP002 "A última fatia de pizza", EP003 "As histórias do
  vovô").

**Verificado:** os tempos dos 3 episódios fecham sem buracos (65 s, 68 s e 72 s); todos os personagens e códigos de rosto
existem no elenco. Três cenas foram trocadas por violarem a regra de segurança infantil (ninguém em cima de geladeira,
janela ou estante).

**Não verificado:** as vozes ainda não foram ouvidas.

**Entrega:** commit `40e905c`, PR #2 juntado ao main (`ae29d1c`).

---

## 14/12/2026 — Pesquisa das referências e guia de shorts (PR #1, juntado)

**Pedido:** criar animações de Roblox para shorts (TikTok, Reels e YouTube Shorts), infantis, de 1 minuto ou mais, que
monetizem rápido, sem dublagem (voz em bipes melódicos, como Undertale). Tudo por scripts Luau no Studio, OBS para gravar,
a montagem deste repositório e o DaVinci Resolve como editor gratuito; nada de CapCut. Público: 10 a 14 anos. Referências:
@YourNoobDude, @Mashles27, @StreenMann e @v1tin.

**O que foi feito:**
- O processo anterior foi encontrado neste repositório (docs 01 a 07 e o guia do Chaos Racing).
- Os 4 canais foram analisados: inscritos, duração, datas e quadro a quadro, pelas miniaturas da linha do tempo do YouTube.
- As regras das plataformas foram levantadas: TikTok Creator Rewards e o programa de parcerias do YouTube, incluindo a
  regra contra conteúdo repetitivo.
- `docs/08-shorts-de-animacao.md`: pesquisa, formato, roteiro de 20 s, procedimento por vídeo, originalidade, regras para
  10 a 14 anos e som.

**Entrega:** commit `1f93e71`, PR #1 juntado ao main (`7d3e2d4`).
