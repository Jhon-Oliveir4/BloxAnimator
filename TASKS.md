# TASKS — registro do trabalho

O mais recente fica no topo. Cada entrada traz o pedido, o que foi feito, como foi verificado e o que ficou pendente.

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
