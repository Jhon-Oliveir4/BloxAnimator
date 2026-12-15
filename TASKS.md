# TASKS — registro do trabalho do BloxAnimator

O mais recente fica no topo. Cada entrada traz o pedido, o que foi feito, como foi verificado e o que ficou pendente.

---

## 14/12/2026 — Episódio BANANA: releitura de um short, dublada com o áudio original

**Pedido:** reproduzir o short "deixa eu comer minha banana em paz" com os mesmos ângulos, "dinâmico e divertido",
banana 3D de verdade na mão do Bubba. O Snuffles fica no lugar de quem geme. Animação fluida, expressões e movimentos
exagerados, banana espatifando no chão. "Apenas o áudio do vídeo original, como se a animação estivesse sendo dublada",
sem som inventado e sem música. Depois: banana menor, título fora do rosto, nada atravessando os móveis, cadeira
empurrada com raiva quando ele levanta, expressões de raiva variando (sem choro e sem olho em espiral) e sem legenda das
falas. Depois: a jogada da banana não dava para entender, as linhas de efeito ficavam paradas e o render inteiro era
refeito a cada ajuste.

**Feito:**
- **`studio/Banana.luau` (novo):**
  - a banana meio descascada (feita de peças, escala 1,15) vai soldada na mão direita;
  - os 13 pedaços do espatifo ficam escondidos debaixo do mapa até a hora do splat;
  - a cadeira empurrada é a cadeira do place com o atributo `BloxAdereco = "Cadeira_Banana"`, que entra no elenco só
    no Play.
- **`studio/Diretor.luau`:**
  - adereços por episódio (`aderecos`: banana, cadeira);
  - evento `objeto`: a banana sai da mão, voa e espatifa, com os pedaços voando para o chão;
  - evento `empurrar`: a cadeira desliza girando e balança para trás;
  - movimento de câmera `chicote`, imitando o celular virando no original;
  - o rosto `EPICO` do compilador agora acha o Decal `ÉPICO` do Studio (antes falhava calado).
- **`studio/RenderizarCena.luau`:** monta a banana, os pedaços e a cadeira na cópia do render. A cadeira original sai do
  mapa durante o render e volta no fim.
- **`montagem/compilar_episodio.py`:**
  - eventos `objeto` e `empurrar`;
  - `ritmo_da_referencia: true`, que transforma a regra de 1,5 a 3 s por plano em aviso, porque os cortes seguem o
    original;
  - `sem_sons` também no `andar`.
- **`montagem/montar_short.py` e `estilo.json`:**
  - o título aceita `y`, `tamanho` e `max_chars_linha` por episódio (no BANANA ele fica pequeno, no topo);
  - legenda das falas desligada (`fala.legenda: false`);
  - linhas de efeito em movimento: 6 desenhos diferentes trocando 15 vezes por segundo (`linhas_desenhos`,
    `linhas_troca_fps`), e os raios giram. Antes era uma imagem parada.
- **Render parcial:**
  - `montagem/emendar_render.py` (novo) compara o ensaio novo com a cena do último render e diz de qual quadro
    recomeçar: o corte de câmera antes da primeira mudança;
  - `RenderizarCena.Comecar(60, quadro)` fotografa só dali em diante, e o `renderizar_cena.py` emenda os quadros novos
    no vídeo anterior;
  - um ajuste só na jogada refaz 139 dos 1265 quadros em vez de todos.
- **Jogada da banana:** ganhou um plano aberto próprio (FOV 88). O braço sobe pelo lado, com o corpo virado para a
  câmera, para a banana aparecer longe da cabeça antes de cair. A posição na tela foi conferida pelo `cena.json`.
- **Correções:**
  - o `RenderizarCena` faz `require` de uma cópia do módulo Banana, porque no modo edição o `require` guardava a
    versão velha;
  - antes de renderizar, uma dica (tooltip) presa do Studio sobre a área do jogo é escondida.
- **Sincronia do áudio:** a montagem adiantava o áudio original em 83 ms, para o primeiro barulho forte cair no t. O
  campo novo `do_inicio: true` do evento `som` faz o arquivo começar exatamente no t (documentado no guia 08).
- **Marca d'água do canal:** `@GLARPE` em Luckiest Guy, branca com opacidade de 32 %, levemente inclinada, no canto
  superior esquerdo, abaixo do título. Fica longe dos rostos e dos botões das plataformas. Vale para todos os
  episódios (`marca` no `estilo.json`) e é posta só na montagem.
- **Postagem:** títulos e hashtags EN e PT, no padrão dos canais de referência, em `saida/BANANA/POSTAGEM.txt`.
- **`animacoes/biblioteca.json`:**
  - 18 poses e 17 ações do Bubba sentado comendo: levar à boca, travar, susto, olhar, tique, tremer, fúria, bater,
    levantar e marcha brava;
  - poses do Snuffles inocente e espiando.
- **Episódios e mapa:**
  - `episodios/BANANA.json` (EN) e `BANANA_PT.json`: 6 planos com os cortes nos tempos do original;
  - `studio/ConstruirMapa.luau`: 7 marcas e 4 câmeras novas.
- **No place, feito à mão:**
  - a cadeira sul da mesa da cozinha foi girada 30°, com a posição antiga guardada no atributo `_cfOriginal`;
  - a mesma cadeira tem o atributo `BloxAdereco`;
  - `HttpEnabled` continua ligado.

**Verificado:**
- `produzir.py montar`: claquete do fim a 0 quadro, desvio de som de 17 ms;
- folha de quadros: cenário completo em todos os planos, sem céu azul;
- as poses de susto e fúria foram conferidas pelas câmeras do vídeo, com as pernas por baixo do tampo da mesa;
- na passagem pela porta do hall, o braço encosta no máximo 0,1 stud no batente (o vão tem 3,9 e o Bubba, 4,0).
- versão final: 1080x1920, 60 qps, 20 s, -12,8 LUFS; o áudio fica a 16 ms do original, medido por correlação;
- jogada: a banana aparece acima da cabeça e cai até o chão (folha de quadros 17,6 a 20 s), e as linhas mudam a
  cada quadro.

**Pendente:**
- o dono assistir e aprovar as versões EN e PT;
- o risco de direitos do áudio original fica com o dono (ver `sons/LEIA.md`);
- nada commitado: falta o "pode" do dono.

---

## 14/12/2026 — Render quadro a quadro (sem OBS), memes e versões EN/PT

**Pedido:** "Mas será que é necessário gravar a tela? [...] encontre uma maneira eficaz de fazer isso para destravar a
operação". Depois: cachorro cinza, salto de tela, sons iguais às referências (memes do myinstants), música sem direitos,
volume igual às referências e "vídeo com texto em inglês e português".

**Feito:**
- **Render quadro a quadro, sem gravar a tela:** `studio/GravadorCena.luau` anota a cena no Play (posição de cada peça,
  câmera, rostos, claquete); `studio/RenderizarCena.luau` refaz cada quadro no modo edição e `montagem/renderizar_cena.py`
  fotografa a área do jogo (Studio maximizado na tela virtual 2160x3840). Nenhum quadro repetido ou perdido; espera a
  roupa remontar depois de cada corte; trava contra a janela sair do lugar. `RodarEpisodio` liga o gravador com o
  atributo `BloxGravarCena`. O place ficou com `HttpService.HttpEnabled = true` (o Play manda a cena ao computador).
- **Personagem cinza:** a pintura do R6 falha se uma imagem não carrega. Bubba: endereço antigo da camisa. Snuffles: o
  rosto NEUTRO do kit (4863858961) quebra o corpo todo; trocado pelo FELIZ (4863858079) no modelo e no kit.
- **Som:** 66 memes do myinstants e 10 músicas do Kevin MacLeod (origem e licença em `sons/LEIA.md`); análise das
  referências com yt-dlp (12 shorts) e comparação de forma de onda; DEMO refeito com meme a cada 2 ou 3 s; volume -12
  LUFS.
- **Versões:** `episodios/DEMO_PT.json` (título e falas em português) usa o mesmo render do DEMO.

**Verificado:** `produzir.py montar` aprovou os dois (sem tranco, claquete do fim a 1 quadro, desvio de som 14 ms);
volume medido -11,8 LUFS; folha de quadros sem personagem cinza, sem nomes, sem linhas; 9 memes achados no áudio final.

**Pendente:**
- o dono assistir e aprovar os dois vídeos; crédito do Kevin MacLeod na descrição ao postar;
- testar os outros 29 rostos do kit na tela (só o NEUTRO do Snuffles foi achado quebrado);
- render leva ~7 min com o Studio fora de foco; dá para acelerar;
- atualizar os guias 05 e 08 (o OBS deixou de ser o caminho principal);
- nada commitado: falta o "pode" do dono.

---

## 14/12/2026 — DEMO animado: o corpo sai do lugar e nada atravessa

**Pedido:** "os personagens continuam no mesmo lugar e os membros estão atravessando, verifique como as animações são
feitas pelas referências [...] e em seguida comece a demo". Depois: "Estou identificando frames com apenas um fundo
verde, isso não é para ficar na animação".

**Feito:**
- **Estudo:** 2ª rodada quadro a quadro (deslocamento, braços longe do corpo, rostos). O resultado está no guia 04,
  seção 6 ("O corpo sai do lugar e nada atravessa").
- **Ferramentas novas em `animacoes/blender/`:**
  - `r6.py`: poses com nomes do corpo; raiz que anda; `apoiar` (pé no chão); `corrigir_chao`; `conferir`.
  - `conferir.py`: acha membro atravessando e pé dentro do chão.
  - `acoes_demo.py`: as 8 ações do DEMO.
  - `exportar_para_studio.py`: o conversor do próprio plugin, gravando em JSON.
  - `render_quadros.py`: agora renderiza também de lado.
- **`studio/ImportarAnimacao.luau` (novo):** monta a KeyframeSequence a partir do JSON, sem clicar no plugin.
- **`studio/Diretor.luau`:**
  - uma KeyframeSequence `<Personagem>_<ação>` substitui a ação da biblioteca (o roteiro não muda);
  - o ciclo de passos toca em laço no `andar`;
  - a última pose fica segurada (quem caiu fica no chão);
  - `Preparar()` põe câmera, clima e atores no 1º plano antes de qualquer espera;
  - em Play, publica a câmera nos atributos `BloxCameraCF`/`BloxCameraFOV`.
- **`studio/RodarEpisodio.server.luau`:** chama `Preparar()` antes da espera; o atributo `BloxEsperarAntes` aumenta a
  espera, para o Claude ligar a gravação de ensaio.
- **Marcas novas** (`ConstruirMapa.luau` e place):
  - `Ator_Sala_Tapete`: onde o Bubba cai, fora do caminho da mesa e do Snuffles.
  - `Ator_Sala_TV_Heroi`: o Snuffles virado para a câmera.
  - `Camera_Sala_Corrida`: do canto da TV; a corrida vem na direção da lente.
  - `Camera_Sala_TV_DeBaixo`: o Snuffles visto de baixo.
  - `Camera_Porta_Close`: a Ruby na porta.
- **`episodios/DEMO.json`:**
  - a corrida vai ao `Sala_Tapete`;
  - câmeras novas nos planos 3 a 7;
  - close do sofá com FOV 60, empurrando a câmera;
  - o Snuffles vira para a câmera no plano 5.
  - Os tempos e as marcas de som não mudaram.
- **No place:** as 8 animações em `ServerStorage.BloxAnimator_Animacoes` (Bubba: sentar, levantar,
  correr_de_desenho, tropecar_e_cair, rir; Ruby: ficar_bravo, lancar_chinelo; Snuffles: pose_de_heroi).

**Verificado:**
- `conferir.py` nas 8 ações: nada atravessa e nada entra no chão. A exceção é o T do grito da Ruby, em que o braço
  encosta 0,06 stud no ombro.
- 5 ensaios do DEMO em Play no Studio, gravados pelo MCP: 35 eventos, nenhuma falta, nenhum tranco.
- No último ensaio:
  - nenhum quadro com fundo verde: a sala aparece desde o 1º quadro, com o clima certo (conferido por cor, quadro a
    quadro);
  - o corte de 15,4 s entre as duas claquetes não tem quadro verde nem claquete.
- Testes: 36 OK.

**De onde vinham os quadros verdes:** o Play já mostrava o mundo enquanto o episódio esperava para começar, e a câmera só
ia para a sala na largada. Na montagem, o vídeo começa depois da claquete. Mesmo assim, agora a câmera já está no 1º
plano desde o primeiro quadro.

**Pendente:**
- Gravar de verdade em Run (F8) com o OBS, em 9:16. Os ensaios foram em Play, numa janela larga, e cortados ao meio.
- Os efeitos de tela, os sons e o chinelo voando são da montagem e ainda não existem no ensaio.
- A piscada nas poses seguradas ainda não foi feita.

---

## 14/12/2026 — Plugin do Cautioned instalado no Blender e no Studio

**Pedido:** "Pode instalar" (o plugin do Blender para fazer as animações do DEMO).

**Feito:**
- Baixei o `rbx_anims_v3.1.3.zip` da página de versões do GitHub. A versão é a que os guias 04 e 09 fixam.
- O sha256 bate com o publicado. Li o manifesto e procurei acessos de rede no código: só endereços do Roblox
  (login OAuth do Roblox e download de malhas) e o localhost. Nada de telemetria.
- Instalei pela linha de comando do Blender 5.3.1, no repositório de extensões do usuário.
- Conferi o item 16708835782 da loja: é o mesmo que o README oficial indica. O dono aparece como "CAUTlONED"
  (com "l" minúsculo), que é a conta do autor.
- Versões anotadas no guia 09, seção 7.

**Verificado:** o Blender rodado em segundo plano mostra a extensão ligada e carregada, o painel "RBXMonkey" e a
biblioteca de compressão (`backports.zstd`) funcionando.

**Studio:** o dono pôs o item no inventário pela loja. O Claude instalou no Studio pela Caixa de ferramentas
(Inventário → Meus plugins → Instalar). A pasta `InstalledPlugins\16708835782` apareceu.

**Rig do Bubba no Blender (mesma rodada):**
- A exportação nova do plugin (.rbxm) exige login do Roblox dentro do Blender, porque baixa as malhas da loja. Ela não
  foi usada: o login é do dono.
- Usada a exportação antiga, em .obj: os dados do esqueleto vão dentro do arquivo e não precisa de login.
- O plugin lê a peça principal do modelo. O `CreateHumanoidModelFromDescription` deixa a cabeça como peça principal, e
  assim o esqueleto saía só com a cabeça. Agora `MontarElenco` põe a `HumanoidRootPart`, e no place os três já estão
  assim.
- O "Center Rig" do plugin leva o boneco para a origem. Depois de exportar: Clean Meta Parts e o Bubba de volta à marca.
- No Blender saíram 9 ossos: raiz, tronco, cabeça, braços, pernas, bigode e cabelo.

**Estudo das referências (pedido do dono: "veja como as referências animam e o estilo de câmera, ângulos, tipos de
animações e VFX"):**
- O vídeo mais visto de cada um dos 4 canais, quadro a quadro.
- O resultado está no guia 04, seção 6 ("O que as referências fazem no movimento"), e no guia 05, seção 2 (câmera e
  efeitos).
- Em resumo: pose a pose, com estalo em 2 a 4 quadros e pausa de 0,3 a 1,2 s com tremor; poses extremas de R6;
  câmera baixa com objeto enorme na frente; transição por clarão; aura de energia.

**Animação de teste "Bubba_Bravo"** (2,4 s, feita por script no Blender, no estilo do estudo):
- Antecipação, estalo para os braços em V com a cabeça para trás, pausa tremendo e pisada com o corpo inclinado.
- Achado: no R6 a junta do ombro fica na borda do tronco. Por isso, braço "reto para cima" é por volta de 145°; com 180°
  o braço tapa a cabeça.
- As poses foram conferidas por render. O servidor do Blender entrega a animação (10 KB, 73 quadros a 30 fps).

**Ida e volta funcionando:**
- O dono permitiu a rede do plugin, só para `localhost:31337`.
- Pelo Blender Sync, o plugin achou o esqueleto do Bubba e importou a animação: 56 quadros-chave e 2,4 s.
- Salva como KeyframeSequence, movida para `ServerStorage.BloxAnimator_Animacoes.Bubba_Bravo`, com `Loop = false`.
- Tocada no Play com `KeyframeSequenceProvider:RegisterKeyframeSequence`, como o Diretor faz, **sem publicar nada**.
- Fotos pelo MCP aos 0,5 s (braços em V) e aos 1,55 s (perna levantada, corpo inclinado): as poses saíram iguais às
  do Blender.
- O `MontarElenco` do place foi atualizado com a mesma troca de peça principal. Place salvo.
- Os scripts do fluxo estão em `animacoes/blender/`, com um `LEIAME.md` do passo a passo.

**Pendente:**
- Animar as ações do DEMO com esse fluxo e rodar o DEMO no Run (F8).
- O Blender aberto pelo Claude fica ligado com o servidor até o fim da sessão.
- Montar o rig R6 dos personagens no Blender e fazer as animações do DEMO.

---

## 14/12/2026 — Elenco do DEMO montado: Bubba, Ruby e Snuffles com rostos de desenho

**Pedido:** puxar da loja do Roblox rostos de expressão exagerada iguais aos dos vídeos de referência, sem os
rostos clássicos ("genéricos, sem expressões exageradas").

**Referência:** capas dos vídeos mais vistos dos 4 canais (`metricas/referencias.json`). Os canais usam rostos
desenhados à mão: sobrancelha marcada, olhos grandes, boca exagerada e fundo transparente sobre a cabeça R6.

**Feito:**
- Rostos: 30 decals gratuitos da Creator Store nesse traço, 10 por personagem (kit da docs/02, seção 3), em
  `ServerStorage.BloxAnimator_Rostos`. O Snuffles usa um kit inteiro de um mesmo autor (focinho com 10 expressões).
- Atores R6 em `workspace.BloxAnimator_Elenco`, montados com `HumanoidDescription` (catálogo Roblox, sem scripts):
  - Bubba: camisa xadrez com camiseta mostarda, jeans, cabelo clássico da Roblox, bigode largo.
  - Ruby: blusa vermelha com avental, saia longa marrom, coque alto com lápis espetado.
  - Snuffles: caramelo, orelhas caídas, bandana vermelha, R6 em 60%.
- Novo `studio/MontarElenco.luau`: refaz o elenco e os rostos do zero, com todos os IDs e os ajustes medidos no Studio:
  - bigode menor e mais alto, para não tapar a boca;
  - coque mais alto, para a franja não cobrir os olhos;
  - lápis atravessando o coque.
- `studio/Diretor.luau`: a altura do ator na marca considera a escala do modelo. Sem isso, o Snuffles flutuaria
  1,2 stud.
- `episodios/DEMO.json`: o grito "BETO!" virou "BUBBA!".

**Correções pedidas pelo dono no caminho:**
- Pés atravessando o chão: o pivô desses modelos fica 1,5 stud abaixo da raiz. Agora o posicionamento é pela raiz.
- Cabelo flutuando atrás da cabeça: cabelos novos de UGC não encaixam no R6. O Bubba passou a usar um cabelo da
  própria Roblox.
- Calças do Bubba e da Ruby trocadas.
- Nada de renda nem short curto: animação infantil. A Ruby ficou com saia longa.

**Verificado:**
- `MontarElenco.Montar()` rodado no Studio: o resultado é igual ao montado à mão. Pés em y = 0; ajustes aplicados.
- Fotos de frente e de lado, e grade das 10 expressões de cada um.
- Diretor atualizado no Studio e carregando (`require` ok). Testes: 36 OK. Place salvo.

**Não verificado:** o DEMO ainda não rodou com esse elenco (Run/F8). As animações continuam as feitas em código;
o Blender ainda não foi instalado.

**Pendente:** plugin do Blender (precisa do "pode" para instalar), animações do DEMO no Blender, rodar o DEMO e
gravar vídeo. Os outros 8 personagens da família ainda não foram montados.

---

## 14/12/2026 — Luz e fundo da casa refeitos

**Pedido:** "Iluminação e background ficaram ruins."

**Causa (vista nas fotos):**
- Teto cinza-escuro: a luminária ficava entre a lâmpada e o teto e fazia sombra nele.
- Luz chapada e amarelada: ambiente escuro e acinzentado, filtro quente e o sol quase sem entrar pelas janelas.
- Fundo: prédios cinza ao longe, grama lisa até o horizonte, rua que acabava em x = ±160 e o vazio azul depois.
- Sofá e poltrona cinza-escuros, paredes de fora com outro tom por dentro.

**Feito (`studio/ConstruirMapa.luau`):**
- Luminárias sem sombra. `dia_quente`: sol de fim de tarde entrando pela frente e pelo lado (latitude 55, 15h12),
  ambiente mais claro e neutro, mais cor e contraste, luz do céu rebatendo dentro (`EnvironmentDiffuseScale` 1).
- Atributo `Tecido` no lugar: pinta o estofado do modelo da loja (sofá azul-petróleo, poltrona mostarda).
- Paredes da sala e de fora no mesmo branco quente.
- `construirHorizonte`, feito de peças e com semente fixa:
  - chão até o horizonte;
  - 36 morros em dois anéis;
  - fileiras de árvores de desenho e um anel solto mais longe.
- Rua, calçadas e faixa tracejada até x = ±400. Os prédios saíram; entraram 3 casas do outro lado da rua e 2 atrás
  do quintal.

**Verificado:** fotos pelo MCP da sala (dos dois lados), da cozinha, do quarto da Vexa, da fachada e da vista para a
rua. Place salvo.

**Não verificado:**
- Os climas `madrugada_azul`, `noite_roxa` e `imaginacao` não mudaram e não foram revistos com o fundo novo.
- As casas vizinhas são todas o mesmo modelo da loja.

---

## 14/12/2026 — Casa redecorada e primeiro DEMO rodado no Studio

**Pedido:** "Os móveis estão de qualquer jeito: tem um sofá na porta, a televisão está de costas, não tem detalhes pequenos
como cortinas, tapetes, quadros na parede, lâmpadas, portas de verdade. Deixe um ambiente organizado e bonito e em seguida
rode o demo." Depois: "verifique a TASKS.md e veja o que precisa ser feito para começar a demo".

**Causa:** o construtor girava o modelo da loja 90° sozinho quando o lado comprido não batia com a caixa. Por isso a TV
ficou de costas e o sofá atravessado na porta de entrada.

**Feito (`studio/ConstruirMapa.luau`):**
- `lugar(...)` aceita a frente do móvel (`"-z"`, `"+z"`, `"-x"`, `"+x"`); com frente marcada o modelo nunca vira sozinho.
  O atributo `Giro` do modelo guardado corrige a frente de cada modelo da loja (Sofa 180, Poltrona -90, conferidos por foto).
- Atributo `Colcha` no lugar da cama: cada quarto pinta a sua colcha (azul, amarela, rosa).
- Novo tipo `Poltrona` (loja: 5474392942).
- Layout novo:
  - sala: TV num rack na parede do fundo, sofá de frente para ela, poltrona de lado, mesa de centro, porta de entrada livre;
  - cozinha: pia e fogão no fundo, coifa, armário alto, bancada com micro-ondas, geladeira de peças, mesa no meio;
  - quartos: camas com cabeceira na parede, criados-mudos com abajur, guarda-roupas, estantes, escrivaninhas com cadeira.
- `decorarCasa`, feita de peças, sem loja:
  - 6 portas de verdade, abertas para dentro;
  - 11 cortinas com varão (até o chão na sala);
  - quadros com desenhos originais e relógios;
  - tapetes, luminária de chão, abajures (luz do grupo Casa);
  - estantes com livros, mancebo, banco com casacos, baú de brinquedos e pufes.
- Marcas novas para o layout: `Sala_Sofa`, `Sala_TV`, `Porta_Frente` (agora dentro da sala), `Cozinha_*`, `Quarto_*`,
  `Sala_Aberto`, `Sala_Sofa_Close`, `Quarto_Zuko_Aberto`.
- **Branch dos Blitz juntado** (`feature/elenco-blitz-e-metricas`, que não tinha entrado no `main`): a casa nova ficou,
  com os nomes novos nos quartos, camas, portas e marcas (Pipo → Zuko, Zuzu → Pip, Kika → Vexa, Pudim → Snuffles).

**Verificado:**
- Fotos pelo MCP da sala, da cozinha, do hall e dos dois quartos.
- Place salvo.
- **DEMO rodado no Run (F8)** com bonecos R6 provisórios, sem rosto, ainda com os nomes antigos (antes de juntar o branch dos Blitz) e
  `BloxGravarMesmoComFaltas`:
  - 34 eventos, de 0 a 15,0 s;
  - claquete no começo e no fim;
  - cada evento a menos de 15 ms da hora marcada;
  - a câmera do Studio seguiu as marcas (visto pela tela).
- Depois do teste, os bonecos e os dois atributos foram apagados (o place não finge ter elenco).

**Aprendido no Studio (guia 08, seção 9):**
- No Run (F8) o diretor comanda a câmera do Studio; no Play ele não comanda (a tela mostra o jogador).
- No Run, o `screen_capture` do MCP não funciona: a foto é da tela do computador.
- No modo de edição a claquete trava (o `Heartbeat` não roda): o teste é sempre no Run.

**Para começar o DEMO de verdade, ainda falta (com o dono):**
1. Elenco: Bubba, Ruby e Snuffles (os do DEMO) montados em `workspace.BloxAnimator_Elenco` e os rostos do kit em
   `ServerStorage.BloxAnimator_Rostos`, com os rostos exagerados da loja do Roblox.
2. Animações das cenas de destaque no Blender (plugin do Cautioned), não só as poses por dados.
3. Luz e fundo melhores: o teto fica escuro, a luz é chapada e pela janela só aparecem prédios cinza.
4. Senha do WebSocket do OBS na variável `OBS_WS_SENHA`.
5. Tela virtual em pé (pede administrador).
6. Gravar: `python montagem/produzir.py gravar DEMO iniciar`, atributo `BloxEpisodio` = `DEMO`, Run (F8).

**Não verificado:**
- O modelo `Geladeira` da loja continua em `BloxAnimator_Modelos`, mas não é mais usado (a geladeira agora é de peças).
- As marcas fora da casa não mudaram e não foram revistas agora.

---

## 14/12/2026 — Place salvo, iluminação, qualidade e móveis da casa

**Pedido:** "Pode configurar tudo, inclusive a mobília da casa está bagunçada e a iluminação precisa de configurações.
Salvar place, mudar iluminação, pôr a qualidade da imagem no máximo."

**Feito:**
- Place salvo em `Documentos\BloxAnimator\BloxAnimator - Mapa.rbxl` (Arquivo → Salvar em arquivo, pela tela).
- Qualidade do editor no nível 21 (`settings().Rendering.EditQualityLevel`, aparece "Q21" no Studio).
- Iluminação:
  - o Studio atual não tem mais `Lighting.Technology`; o equivalente ao "Future" é `LightingStyle = Realistic` com
    `PrioritizeLightingQuality` ligado;
  - apagados os efeitos que o place novo traz (`Atmosphere`, `Bloom`, `SunRays`, `DepthOfField`), que somavam com os `BA_*`
    (duas atmosferas e dois blooms);
  - luz dos cômodos de dia de 0,45 para 0,8 (`dia_quente`, `imaginacao`, `estudio`): a sala de aula estava escura.
- Móveis: o "sofá" era uma poltrona e a "escrivaninha" um balcão com caixa registradora (achados pelo nome nos pacotes).
  Foram escolhidos na loja (grátis) e guardados em `ServerStorage.BloxAnimator_Modelos`:
  - casa: Sofa 92982306408227, TV 81315210701182, Tapete 72891642407303, Roteador 956230491, Geladeira 129084433849097,
    Fogao 77363616100374, MesaJantar 85705043787523, Cama 15495153644, Escrivaninha 1460480546 (`ManterTamanho`);
  - quintal e rua: CasinhaCachorro 110522270152316, Balanco 137754462837017, Varal 4626280898, CasaVizinha 91447454268215;
  - escola: Armarios 15153384763, Carteira 100136976689828, MesaProfessor 132083867810714, CestaBasquete 829830744;
  - imaginação: Cristal 106240494914182, ArvoreMagica 10708975544, Castelo 13501370656 (torre; os castelos inteiros
    passavam de 300 peças).
- `ConstruirMapa.luau`: caixas do sofá, da mesa da cozinha e das camas no tamanho de um R6; iluminação nova; efeitos
  padrão apagados.

**Verificado (fotos pelo MCP):** sala, cozinha, quarto, quintal, sala de aula e ilha da imaginação. Os 112 lugares
preenchidos, nenhuma caixa azul. O place salvo.

**Não verificado:**
- As marcas de câmera no enquadramento em pé (2160×3840) e o Play.
- Os modelos da loja não são da conta Roblox: foram escolhidos pelo nome e tamanho, sem olhar cada um de perto. A TV traz
  a marca "LG" no nome do modelo; falta ver se aparece na tela.
- A cama ficou baixa (modelo de colchão baixo) e a escrivaninha está sem cadeira.

---

## 14/12/2026 — MCP conferido e place de gravação montado

**Pedido:** "Abri o place no Studio, verifique o MCP e faça as configurações."

**Feito (pelo MCP, no place aberto, ainda sem nome):**
- `Baseplate` apagado (guia 07, seção 1).
- Em `ServerStorage`: `ConstruirMapa`, `BloxAnimator.Diretor`, `BloxAnimator.Claquete`, a pasta `BloxAnimator_Modelos` e
  `BloxAnimator_Episodios` com `EP000` e `DEMO` (compilados agora).
- `ServerScriptService.RodarEpisodio`. O atributo `BloxEpisodio` ficou vazio, então o Play não roda nada.
- `ConstruirMapa.Construir()` rodou: 657 peças, 37 marcas, 112 lugares; 82 objetos da conta Roblox entraram e 30 lugares
  ficaram vazios (caixa azul).

**Verificado:**
- `print(workspace.Name)` pelo MCP devolveu `Workspace`.
- O MCP roda Luau, lê a Saída, tira foto da tela do Studio e coloca modelos da loja.
- O MCP **não** lê nem muda `Lighting.Technology` (falta a permissão "RobloxScript").
- Foto da sala da casa conferida.

**Pendente (com o dono):**
- Salvar o place pela primeira vez: File → Save to File, com o nome `BloxAnimator - Mapa`.
- Lighting → Technology → Future, à mão.
- File → Studio Settings → Rendering → Editor Quality Level 21.
- Preencher os 30 lugares vazios e rodar o EP000.

---

## 14/12/2026 — Instalação do computador de gravação (guia 09)

**Pedido:** "Verifique o meu repositório e instale as especificações e programas necessários."

**Feito:**
- Repositório clonado em `Downloads\BEL DEV\BloxAnimator`.
- Instalados pelo winget, com a aprovação de administrador feita pelo dono: Git 2.56.1 e Blender 5.3.1.
- Já estavam instalados: driver NVIDIA 621.01, Python 3.12.10, FFmpeg 9.1, OBS 33.0.3 e Roblox Studio 0.750.
- Perfil e cenas "Shorts Vertical" instalados no OBS, com o atalho na Área de Trabalho.
- Biblioteca de sons gerada (`produzir.py sons`): 92 arquivos e `sons/sons.json`.
- Tabela de versões do guia 09 (seção 7) preenchida.

**Verificado:**
- 25 testes passaram.
- `git --version` e `blender --version` respondem.
- O MCP do Studio está conectado, mas não havia place aberto.

**Pendente (com o dono):**
- Tela virtual em pé (pede administrador).
- Senha do WebSocket do OBS na variável `OBS_WS_SENHA`.
- Plugins do Cautioned no Studio e no Blender.
- Abrir o OBS pelo atalho e conferir HEVC NVENC, CQP 16, P7.
- Abrir o place `BloxAnimator - Mapa` e rodar a conferência do MCP (guia 09, seção 2).

---

## 14/12/2026 — Elenco "Os Blitz", público geral e módulo de métricas, referências e agenda de envios

**Pedido:**
- Nomes novos para o elenco, mais legais. O dono escolheu a base "Os Blitz" e os nomes Zuko, Tiny, Bubba, Snuffles,
  Rocket, Wafflez, Pip e Jet.
- Um módulo para analisar leads, CTR e melhorias que também:
  - organize os envios por demanda (ex.: 2 vídeos por dia);
  - escolha os melhores horários, títulos e hashtags;
  - faça testes;
  - entregue um relatório de melhorias e tendências;
  - analise as referências.
- A publicação é feita pelo Claude no navegador do computador de gravação.
- **Decisão do dono:** o canal passa a ser de público geral (adolescentes e adultos, o público atual do Roblox), sem
  mirar em criança pequena, e os vídeos vão como "não é feito para crianças".

**Feito:**
- **Elenco renomeado em todo o projeto** (guias, `elenco.json`, DEMO, mapa, testes). Família Blitz:
  - Zuko, Pip e Vexa (os filhos);
  - Mama Ruby e Papa Bubba;
  - Vô Jet e Vó Tiny;
  - Snuffles, o cachorro;
  - Rocket, o amigo, e Prof. Crank.
- **Personagem novo:** Wafflez, o gato que rouba a comida, com voz de miado.
- **Público geral** no README, no CLAUDE.md e no guia 01 (seção 6), com o dado de idade do Roblox (fev. 2026).
- **`metricas/`:**
  - leitura de CSV e XLSX em português e inglês;
  - análise de leads, CTR, gancho, retenção, fórmula do título, hashtags, horário, dia, duração, molde, elenco, testes
    A/B entre episódios e tendências semanais;
  - análise das referências;
  - relatório de melhorias com a prova ao lado de cada uma;
  - pacote `para_o_claude.md`;
  - agenda por demanda com pastas de envio prontas e o registro do que foi publicado.
- **Comandos novos:** `produzir.py metricas | agenda | publicado`.
- **Dados públicos de 160 vídeos** dos 4 canais de referência em `metricas/referencias.json`, sem descrições nem contatos.
- Guia 10 e regras no CLAUDE.md.

**Verificado:**
- 36 testes.
  - 9 deles são do módulo novo, com dados inventados: leitura de CSV e XLSX, fórmulas, análise completa, vencedor do teste,
    agenda com 2 por dia, pastas, registro de publicação, marcação "feito para crianças" e vídeo com menos de 48 h.
- Relatório gerado com as referências reais.

**Não verificado:**
- Os nomes das colunas de cada plataforma vieram de guias de terceiros. A primeira exportação real pode pedir apelidos
  novos em `colunas.json`.
- A publicação pelo navegador ainda não foi feita.
- As vozes de Wafflez e do resto do elenco ninguém ouviu.

---

## 14/12/2026 — Biblioteca de sons gerada por script e limpeza deste computador

**Pedido:** "Monte a biblioteca de sons e em seguida limpe os arquivos que estão no local deste computador, deixe tudo no
github configurado."

**Feito:**
- `montagem/gerar_sons.py`: 27 sons (92 arquivos) gerados por síntese, com semente fixa.
  - Nada foi baixado e os sons são nossos, sem licença de terceiros.
  - Lista: impactos (tombo, "tum", tapa, brilho, bonk, boing, pof), whooshes, passos em 4 chãos, aterrissagem, objetos,
    interface, 3 ambientes e 3 músicas em loop.
  - Cobre todos os sons que a biblioteca de animação e os roteiros usam.
- `produzir.py sons` gera e mede a biblioteca.
- O `preparar_sons.py` e a mixagem leem WAV sem FFmpeg, como reserva.
- `sons/LEIA.md`, guias 04 e 08, README.

**Verificado:**
- 25 testes. Os 3 novos conferem:
  - que todo som usado existe no catálogo;
  - que gerar de novo dá arquivos idênticos;
  - que as variações são diferentes entre si.
- Os 27 sons medidos: pico igual (-1 dBFS), ataque medido, nenhum valor inválido.
- O DEMO compilou com a biblioteca real.
- A mixagem do DEMO levou 1,6 s e chegou a -5,1 dBFS antes do volume final.

**Não verificado:**
- Ninguém ouviu os sons ainda. A vitrine (44 s) e o som do DEMO mixado foram enviados ao dono pela conversa.
- O volume final e o FFmpeg só rodam no computador de gravação.

---

## 14/12/2026 — Produção automática: animações R6 prontas e vídeo final montado e conferido

**Pedido:** pesquisar repositórios, sistemas e plugins do próprio Studio que ajudem a otimizar o processo, e subir a PR
mais otimizada possível para gerar animações prontas e vídeos finalizados com edição complexa e profissional no menor
tempo possível, sem perder qualidade nem tempo. Durante o pedido:
- "Sempre verifique as referencias, pode pesquisar, se eles usam r6 ou r15."
- "Vamos usar o que já está validado."

**Decisões:**
- **Corpo R6:** é o que está validado no guia 02 (conferido nas referências). A busca na internet não achou nada sobre os
  4 canais. Por isso a captura por vídeo do Studio (só R15) e o Mixamo saíram do caminho principal.
- **Animação por dados:** poses e ações em `animacoes/biblioteca.json`, tocadas direto nas juntas. Não depende de
  biblioteca de fora: as candidatas achadas (animation-track-2, Crunchyroll, Fluxa) não tinham licença clara ou eram R15.
  O Editor de Animação e o Blender entram nas ações especiais (`ks:<Nome>`).
- **Câmera e tremor:** feitos dentro do diretor. CutsceneService, RbxCameraShaker e spr deixam de ser necessários.
- **Controle do OBS:** escrito só com a biblioteca padrão do Python. O `obsws-python` é GPL-3.0 e não cobre tudo.
- **Pesquisado e anotado:**
  - o MCP embutido do Studio, que tem playtest, Saída e foto da tela, mas os nomes das ferramentas não foram conferidos;
  - o FootIK do luaupawed (MIT, R6), como opção para pés em degrau.

**Feito:**
- `animacoes/`:
  - `elenco.json`: vozes do guia 02 e ritmo de passos do guia 04;
  - `biblioteca.json`: 34 poses e 23 ações com antecipação, "volta" e aterrissagem, mais as marcas de som e os ciclos de
    andar, correr e correr de desenho.
- `montagem/compilar_episodio.py` + `bipes.py`:
  - roteiro por plano → tempos absolutos;
  - vozes geradas com semente fixa;
  - passos por contato do pé;
  - sons das marcas;
  - ajustes de ouvido;
  - variações sem repetir;
  - regras da seção 6.1 do guia 08;
  - o módulo `.luau` para o Studio.
- `studio/Diretor.luau` + `RodarEpisodio.server.luau`:
  - relógio único, claquetes de começo e fim, registro `BLOX|` na Saída e trancos;
  - câmera com movimento e tremores;
  - poses R6 com transição;
  - respiração e aceno em cada bipe;
  - caminhada até a marca;
  - rostos;
  - `Conferir` (faltas antes de gravar);
  - `ExportarAcao` (para o Editor de Animação).
- A `Claquete` ganhou o número de quadros.
- `montagem/montar_short.py` + `estilo.json`:
  - recorte pelo quadro e claquete de fim;
  - efeitos de tela;
  - título, falas e onomatopeias em ASS;
  - mixagem na amostra exata, com a música abaixando na fala;
  - volume em duas passadas;
  - corte curto;
  - conferências da seção 6.2 e o teste de sincronia do EP000.
- Outras peças:
  - `preparar_sons.py`;
  - `obs_controle.py`;
  - `produzir.py`;
  - `episodios/EP000.json` e `DEMO.json`;
  - `sons/LEIA.md`;
  - `.gitignore` (`saida/`, `sons/`).
- Guias atualizados:
  - 04, seção 6 (ferramentas para R6);
  - 08, seção 8 (peças, formato do roteiro e passo a passo);
  - README.

**Verificado:**
- 22 testes (`python -m unittest discover -s montagem/testes`). Eles cobrem:
  - EP000: clarão e bipe no mesmo instante, e cada bipe preso ao seu clarão;
  - DEMO sem erros;
  - o tombo cai exatamente na marca e o impacto entra 1 quadro antes;
  - o whoosh entra 5 quadros antes;
  - o número de passos;
  - as regras que derrubam um episódio;
  - som inexistente;
  - variações sem repetir;
  - o registro e o tempo real;
  - as legendas ASS;
  - o zoom;
  - o grafo do FFmpeg;
  - a mixagem com o ataque na amostra exata;
  - o WAV de ponto flutuante;
  - os clarões;
  - a autenticação e o quadro do OBS.
- Equilíbrio de blocos dos `.luau`.

**Não verificado:** nada rodou no Studio nem com FFmpeg: este computador não tem nenhum dos dois. Os pontos estão no guia
08, seção 8:
- a câmera em Run;
- os eixos das juntas;
- o `ks:` sem publicar;
- a fonte;
- o tempo de mixagem.

**Próximo:** no computador de gravação, rodar o EP000 e o DEMO.

---

## 14/12/2026 — Animação sem o Moon Animator 2: ferramentas grátis e legítimas

**Pedido:**
- Não comprar o Moon Animator 2.
- Achar uma alternativa (engenharia reversa, GitHub, o que for) com a mesma qualidade: animação fluida, com peso e bem feita.

**Decisão sobre o pedido:**
- Engenharia reversa ou cópia do Moon Animator **não**: é pirataria de um produto pago, e as cópias "grátis" costumam vir com
  vírus.
- Em troca, a pesquisa achou um conjunto grátis e legítimo que cobre tudo o que ele faz.

**O conjunto escolhido** (guia 04, seção 6; guia 09, seção 4):
- **Corpo:** Blender + plugin do Cautioned (v3.1.3, GPL-3.0, sincronização ao vivo com o Studio; item 16708835782 na loja).
- **Base com peso:** a captura de animação por vídeo do próprio Studio (beta) e o Mixamo, passando pelo Blender.
- **Ajuste no Studio:** o Editor de Animação (Editor de Curvas, IK) e, como opção, o Apex Animator, anunciado como grátis.
- **Câmera, objetos e tocar tudo junto:** o nosso diretor de cena com CutsceneService, RbxCameraShaker e spr.
- **O Claude também anima** por script Python no Blender, no computador de gravação.
- **Fora:**
  - o Moonlite: só toca arquivos do Moon Animator 2;
  - o Blender MCP: tem telemetria que cede dados para treino de IA.

**Não verificado:**
- O tópico do Apex Animator e as páginas de captura do Roblox foram vistos só pelo resumo da busca: o site do Roblox está
  bloqueado aqui.
- Falta confirmar se a animação feita no Blender toca no Studio sem publicar.
- Nada foi instalado.

---

## 14/12/2026 — Fluxo de gravação e edição, MCP do Studio e instalação do computador de gravação

**Pedido:**
- Como deixar a edição com a mesma dinâmica das referências, bem estruturada e uniforme.
- Como encaixar a sonoplastia sem áudio atrasado.
- Um fluxo otimizado de gravação e edição.
- Depois: considerar que o Claude estará ligado ao MCP do Roblox Studio no computador de gravação, com os plugins e
  repositórios de animação instalados, e deixar tudo pronto com o guia.

**O que foi feito:**
- **`docs/08-fluxo-gravacao-e-edicao.md`:**
  - **A ideia:** um roteiro, um relógio, uma tomada. O Studio corta as câmeras no tempo do roteiro, e a montagem não corta
    nem arrasta nada.
  - **A edição das referências:** cada recurso tem um lugar fixo (Studio, roteiro ou montagem) e uma regra fixa.
  - **O fluxo em 8 passos:** os passos 2, 3, 5, 6 e 7 rodam com um comando.
  - **7 travas contra som atrasado:**
    - relógio no Studio;
    - claquete de começo e de fim;
    - pré-rolo de 60 quadros;
    - registro do tempo real;
    - trancos barram a tomada;
    - sons aparados com o ponto de ataque medido;
    - conferência das durações no arquivo final.
  - **Padrão visual único** num `estilo.json`.
  - **Conferências automáticas:** antes de gravar e depois de montar, com o EP000 como teste de sincronia.
  - O formato do episódio compilado e as peças a construir, na ordem.
  - **Seção 9:** a gravação pelo MCP do Studio (ensaio, tomada, leitura da Saída) e o controle remoto do OBS.
- **`docs/09-instalacao-pc-de-gravacao.md`:**
  - ordem de instalação, com a conferência de cada item;
  - o MCP do Studio;
  - as bibliotecas (spr, RbxCameraShaker, CutsceneService, character-animate, Moonlite);
  - os plugins (Moon Animator 2 legítimo, opcionais);
  - a senha do OBS numa variável que você cola;
  - os ajustes do computador, o registro de versões e o roteiro da primeira vez.
- **`CLAUDE.md`:** as regras do projeto para o Claude do computador de gravação, inclusive as do MCP.
- **Ligações:** guia 01 (procedimento) e guia 05 (caminho antigo `Shorts/scripts`) apontam para o fluxo; README atualizado.

**Verificado:**
- O MCP separado do Roblox (`Roblox/studio-rust-mcp-server`) foi encerrado em 03/04/2026; o Roblox indica o MCP que já
  vem no Studio. A última versão útil do separado foi a v0.2.365, com 6 ferramentas: rodar código, colocar modelo, ler a
  Saída, Play e Stop, script em Play e modo atual.
- Todas as ligações entre os guias existem.

**Não verificado:**
- A página do MCP do Studio (`create.roblox.com/docs/studio/mcp`) não foi lida: este computador bloqueia o site do Roblox.
- O som das referências: ninguém ouviu, e baixar depende de autorização.
- Nenhuma peça do fluxo foi construída: tudo depende da sua autorização, na ordem do guia 08, seção 8.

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
