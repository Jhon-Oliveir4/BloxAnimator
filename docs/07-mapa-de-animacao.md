# Mapa de animação

Um place do Roblox Studio só para gravar os shorts. Nada de jogo, loja ou placar: só cenários, marcas de câmera e luz. Quem
monta a estrutura é o script `studio/ConstruirMapa.luau`.

Pela regra do projeto, **por código só se fazem blocos e chão**. Móveis, árvores, carros e enfeites são **modelos 3D de
verdade da loja do Roblox**: o construtor carrega e encaixa sozinho os da conta oficial do Roblox, como no rea-devtest, e
marca o lugar dos que faltam.

---

## 1. Como construir

1. No Studio: **File → New → Baseplate**. Apague o `Baseplate` e salve com o nome `BloxAnimator - Mapa`.
2. Em **ServerStorage**, crie um **ModuleScript** chamado `ConstruirMapa` e cole nele o conteúdo inteiro de
   `studio/ConstruirMapa.luau`.
3. Abra a Command Bar (**View → Command Bar**), cole a linha abaixo e aperte **Enter**:
   `require(game.ServerStorage.ConstruirMapa).Construir()`
4. A Saída (Output) mostra quantas peças, marcas e lugares foram criados e quantos objetos da loja entraram. A câmera vai
   para a fachada da casa.

**Atalho para um teste rápido:** colar o arquivo inteiro direto na Command Bar também constrói o mapa. Mas aí os comandos
das seções 4 e 5 não ficam disponíveis.

**Pode demorar alguns segundos** na primeira vez: os pacotes da loja são baixados. Se a Saída disser que algum modelo não
carregou, o mapa funciona assim mesmo, com a caixa azul no lugar dele.

Rodar de novo **reconstrói** a pasta `BloxAnimator_Mapa`. Nunca são apagados:
- a pasta `BloxAnimator_Moveis`, com o que você colocar à mão;
- os modelos que você guardar em `ServerStorage.BloxAnimator_Modelos`. **Ctrl+Z** desfaz a construção.

---

## 2. Os cenários

Ficam afastados uns dos outros, para que um não apareça no fundo do outro.

| Cenário | Onde (x) | O que tem |
|---|---|---|
| **Bairro** | 0 | Casa dos Blitz em 2 andares: no térreo, sala, cozinha e hall com escada; em cima, o quarto do Zuko e da Pip, o quarto da Vexa e o hall. Quintal com cerca, varanda com guarda-sol e árvores. Frente com canteiros, vasos e garagem com carro. Rua com postes, árvores, banco, faixa de pedestres e prédios ao longe |
| **Escola** | 220 | Sala de aula com lousa, corredor, refeitório com mesas redondas, pátio com quadra, bancos e árvores |
| **Mundo da imaginação** | 440 | Ilha flutuante com camadas de pedra, 4 ilhotas, arena com 4 tochas, árvores, pedras, flores e poço |
| **Estúdio** | -220 | Fundo infinito: o chão faz uma curva até a parede, sem canto. Serve para closes, reações e efeitos |
| **Bastidor** | -480 | Sala fechada onde o avatar nasce quando se dá Play, longe das cenas |

Esses são os cenários fixos do elenco ([02-elenco.md](02-elenco.md), seção 5).

**Paredes que somem:** cada parede, os telhados e o teto da escola têm o atributo `ParedeRemovivel`. Assim o diretor de cena
pode tirar uma parede para a câmera filmar o cômodo de fora, como num cenário de estúdio de TV.

---

## 3. Marcas para o diretor de cena

Ficam na pasta `BloxAnimator_Mapa/Marcas` e são **invisíveis**.

- **`Camera_*`**: posição e direção de uma câmera. O atributo `FOV` traz o campo de visão sugerido
  ([05-camera-efeitos-e-gravacao.md](05-camera-efeitos-e-gravacao.md), seção 4). Exemplos:
  - `Camera_Casa_Fachada`, `Camera_Sala_Aberto`, `Camera_Sala_Sofa_Close`, `Camera_Escada_DeBaixo`;
  - `Camera_Sala_DaLousa`, `Camera_Corredor_Longo`;
  - `Camera_Arena_DeBaixo` (grande-angular);
  - `Camera_Estudio_Close` e `Camera_Estudio_GrandeAngular`.
- **`Ator_*`**: onde o personagem fica e para onde olha. Exemplos: `Ator_Sala_Sofa`, `Ator_Cozinha_Geladeira`,
  `Ator_Carteira_Zuko`, `Ator_Arena_Heroi` e `Ator_Arena_Rival`.

São 19 marcas de câmera e 18 de ator no total. As marcas são o ponto de partida: o diretor de cena pode mover a câmera
a partir delas.

---

## 4. Objetos 3D da loja

O mapa tem **112 lugares de objetos**. O construtor coloca sozinho **80 deles** com modelos 3D de verdade, publicados pela
**conta oficial do Roblox**. É o mesmo jeito que o rea-devtest usa no lobby (`PropLibrary.luau`), e os números dos modelos
são os mesmos já conferidos lá (06/12/2026) e no Chaos Racing (09/12/2026).

**Como cada objeto entra:**
1. **Baixar:** o construtor baixa o modelo pelo número. Na primeira vez pode levar alguns segundos. O que foi baixado fica
   guardado em `ServerStorage.BloxAnimator_Cache`, então da segunda vez não baixa de novo.
2. **Limpar:** apaga scripts, sons, luzes próprias, assentos e qualquer peça que mexa. Ancora tudo e troca neon por
   material fosco. Modelo com mais de 300 peças fica de fora, para a gravação continuar lisa.
3. **Encaixar:** aumenta ou encolhe o modelo, sem deformar, até caber na caixa azul do seu lugar. Ele fica apoiado no
   chão, com a frente virada para onde a caixa aponta.
4. **Variar:** onde há mais de um modelo (3 árvores, 3 carros, 8 prédios), eles se revezam, para a rua não ficar repetida.

| Pacote (conta Roblox) | O que vira no mapa |
|---|---|
| **Synty City Pack** (6933556508): todas as peças com o mesmo estilo e a mesma textura | Árvores, postes, bancos, lixeiras e saco de lixo, hidrante, caixa de correio, vasos e arbustos, floreiras (de chão e de janela), guarda-sol, mesas e cadeiras (varanda e refeitório), caixas de papelão, carros, van e os prédios ao longe |
| **Modelos clássicos do Roblox** (Tree - Large 56449188, Autumn Tree - Large 56449099, Tree - Medium 56449156, Boulder 235668581, Flowers 56448980, Torch 56447717, Well 56447829) | Mundo da imaginação: árvores, pedras, flores, tochas em volta da arena e poço |

**Os 32 que ficam como caixa azul:** são os tipos sem um modelo da conta Roblox já conferido:
- **Sala e cozinha:** sofá, TV, tapete, roteador, geladeira, fogão, mesa de jantar;
- **Quartos:** 3 camas, escrivaninha;
- **Escola:** mesa do professor, 9 carteiras, armários, cesta de basquete;
- **Quintal e rua:** casinha do Snuffles, balanço, varal, 2 casas vizinhas;
- **Imaginação:** 2 cristais, árvore mágica, castelo.

Antes de desistir, o construtor procura pelo nome nas peças do pacote da cidade (por exemplo, uma peça com "Sofa" no nome).

**Para preencher (uma vez por tipo, vale para todos os lugares do tipo):**
1. Clique numa caixa azul e veja os atributos: **`Tipo`** (por exemplo `Cama`) e **`Loja`** (o que buscar, por exemplo `bed`).
2. Na Toolbox, busque o texto de `Loja`. Prefira modelos da conta **Roblox**, com poucas partes e no estilo do resto.
3. Arraste o modelo para **ServerStorage**, dentro de uma pasta `BloxAnimator_Modelos` e com o nome do tipo: por exemplo,
   `ServerStorage.BloxAnimator_Modelos.Cama`. Para variar, use uma pasta `Cama` com vários modelos dentro: eles se revezam.
4. Na Command Bar: `require(game.ServerStorage.ConstruirMapa).Mobiliar()`. As camas aparecem nos 3 quartos, no tamanho certo.
5. **Se o modelo ficar de costas,** dê a ele o atributo `Giro` = 180 e rode o `Mobiliar()` de novo. Para manter o tamanho
   original, use o atributo `ManterTamanho` = true.

O seu modelo também vale para os tipos que já vêm da conta Roblox: se você guardar uma `Arvore` em `BloxAnimator_Modelos`,
ela passa a ser usada no lugar das árvores da cidade.

**Antes de gravar, esconda as caixas azuis que sobraram:**
`require(game.ServerStorage.ConstruirMapa).MostrarLugares(false)`. Para ver de novo, use `true`. O que você colocar à mão,
fora desse sistema, vai na pasta `BloxAnimator_Moveis`, que nunca é apagada.

---

## 5. Detalhes e luz

**Por código, só blocos, mas com acabamento:**
- **Paredes:** as janelas têm vidro, moldura, peitoril e travessa; as portas têm batente; toda parede alta tem rodapé.
- **Casa:**
  - telhado de duas águas, com beiral, cumeeira e oitões;
  - degrau e marquise na porta;
  - canteiros de terra na frente e entrada da garagem;
  - piso de pedra na varanda do quintal.
- **Rua:** guia nos dois lados, faixa tracejada e faixa de pedestres.
- **Escola:** beiral, marquise na entrada, faixa no piso do corredor e quadra pintada no pátio.
- **Mundo da imaginação:** a arena tem borda.

**Luz:** o clima `dia_quente` usa os números aprovados no rea-devtest, o meio-termo entre "fraco demais" e "forte demais":
- branco ao sol não estoura;
- rosto na sombra continua legível;
- só lâmpada tem brilho;
- o fundo fica um pouco mais claro que a frente.

O céu tem sol, estrelas e nuvens de verdade. Cada clima também acende e apaga as luzes do mapa:

| Clima | Quando | Luzes |
|---|---|---|
| `dia_quente` | o padrão: casa, rua e escola de dia | cômodos fracos, postes apagados |
| `madrugada_azul` | começo do dia, alguém acordando, cena de "missão secreta" | cômodos, postes, arandela e tochas acesos |
| `noite_roxa` | noite, susto, "todo mundo dormindo" | tudo aceso e mais forte |
| `imaginacao` | mundo da imaginação, lutas épicas | tochas acesas |
| `estudio` | estúdio de fundo infinito | luz principal, de preenchimento e de contorno |

**Comandos:**
- Trocar o clima: `require(game.ServerStorage.ConstruirMapa).Clima("noite_roxa")`.
- Trocar a cor do fundo do estúdio: `require(game.ServerStorage.ConstruirMapa).CorDoEstudio(Color3.fromRGB(255, 220, 120))`.

O construtor também liga a iluminação mais bonita, a que faz a luz do sol entrar pelas janelas e as lâmpadas projetarem
sombra. No Studio atual (14/12/2026) a opção **Technology não existe mais**: o equivalente ao antigo "Future" é
**Lighting → LightingStyle = Realistic** com **PrioritizeLightingQuality** marcado. O construtor faz isso sozinho e
apaga os efeitos que o place novo já traz (`Atmosphere`, `Bloom`, `SunRays`, `DepthOfField`), para não somarem com os
nossos (`BA_*`).

**Ao ajustar a luz:** mexa num número de cada vez, em passos pequenos, e olhe a casa por dentro e a rua antes do próximo.
Foi o que funcionou no rea-devtest.

---

## 6. O que ainda não foi verificado

- **Primeira construção (14/12/2026):** o script rodou no Studio pelo MCP. Os 112 lugares ficaram preenchidos (80 da conta
  Roblox, 32 escolhidos na loja e guardados em `ServerStorage.BloxAnimator_Modelos` no place salvo). Os números de cada
  modelo estão no `TASKS.md`. Ainda falta ver cada marca de câmera pelo enquadramento em pé.
- **Os modelos da loja:**
  - os números, nomes e tamanhos foram lidos da loja pública para os outros jogos, mas ninguém viu os modelos no Studio;
  - falta conferir se carregam pela Command Bar: o construtor tenta dois caminhos, `InsertService` e `GetObjects`;
  - falta conferir se a frente de cada um ficou para o lado certo.
- **O telhado:** se aparecer de cabeça para baixo (as águas subindo para fora), a peça em cunha está virada ao contrário.
  Troque o giro das águas no construtor.
- **O fundo infinito sem canto aparente:** falta conferir na câmera se a curva some de verdade.
- **Os 32 tipos sem modelo conferido:** a escolha na Toolbox depende do computador sem bloqueio do Roblox.
