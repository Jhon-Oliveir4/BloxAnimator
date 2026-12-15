# Instalação do computador de gravação

O que instalar e configurar no computador que grava os shorts, na ordem, e como conferir cada item. Este computador de
trabalho só prepara os arquivos: aqui não se instala nada disto.

**A máquina:**
- Core i5 de 11ª geração, RTX 3060 de 12 GB, 16 GB de RAM, SSD NVMe de 1 TB;
- monitor KBZ Full HD de 180 Hz (principal) e monitor LG Full HD de 75 Hz (secundário).

**Regras para tudo que entra:**
- **Versão fixa e anotada:** cada versão instalada vai para a tabela da seção 7, e só se atualiza de propósito.
- **Fonte oficial:** nada de cópia "crackeada", instalador de site estranho ou repositório sem dono claro.
- **Quem instala:** o que pede administrador ou senha é você quem instala. O Claude não digita senha.

---

## 1. Ordem de instalação

| # | O quê | De onde | Quem | Como conferir |
|---|---|---|---|---|
| 1 | Driver da NVIDIA (versão "Studio") | site da NVIDIA ou o app NVIDIA | você | o Gerenciador de Dispositivos mostra a RTX 3060 sem aviso |
| 2 | Tela virtual em pé (Virtual Display Driver) | [05-camera-efeitos-e-gravacao.md](05-camera-efeitos-e-gravacao.md), seção 3 | você (pede administrador) | Configurações → Tela mostra a 3ª tela, 2160×3840 a 60 Hz |
| 3 | Git | `winget install --id Git.Git -e` | você | `git --version` |
| 4 | Python 3.12 | `winget install --id Python.Python.3.12 -e` | você | `py -3.12 --version` |
| 5 | FFmpeg | `winget install --id Gyan.FFmpeg -e` | você | `ffmpeg -version` (anote a versão) |
| 6 | OBS Studio 30.2 ou mais novo | `winget install --id OBSProject.OBSStudio -e` | você | abre sem erro |
| 7 | Perfil e cenas "Shorts Vertical" | `obs\instalar-shorts-vertical.ps1` deste repositório | você ou o Claude | o atalho "OBS - Shorts Vertical" abre o perfil certo |
| 8 | Controle remoto do OBS (WebSocket) | já vem no OBS: Ferramentas → Configurações do servidor WebSocket | você | seção 5 |
| 9 | Roblox Studio | site do Roblox | você (você faz o login) | abre o place em branco |
| 10 | Claude (app de computador, aba Code) | site da Anthropic | você | abre e entra na sua conta |
| 11 | Este repositório | `git clone https://github.com/GabrielCaSantana/BloxAnimator.git` | o Claude | a pasta tem `docs`, `studio`, `obs` e `montagem` |
| 12 | MCP do Roblox Studio | seção 2 | você liga; o Claude confere | seção 2 |
| 13 | Bibliotecas de animação (Luau) | seção 3 | o Claude | seção 3 |
| 14 | Blender (4.2 ou mais novo) | `winget install --id BlenderFoundation.Blender -e` | você | abre sem erro |
| 15 | Plugins (Studio e Blender) | seção 4 | você instala; o Claude confere | aparecem na aba Plugins do Studio e no painel lateral do Blender |

---

## 2. MCP do Roblox Studio

O MCP liga o Claude ao Studio aberto. O que ele faz no fluxo está no
[08-fluxo-gravacao-e-edicao.md](08-fluxo-gravacao-e-edicao.md), seção 9.

**Qual usar:** o **MCP que já vem dentro do Studio**. O servidor separado que o Roblox publicava no GitHub
(`Roblox/studio-rust-mcp-server`) foi **encerrado em 03/04/2026**, e o próprio Roblox manda usar o do Studio. A página
oficial é `create.roblox.com/docs/studio/mcp`. **Não foi lida:** este computador de trabalho bloqueia o site do Roblox.
Abra a página no computador de gravação e siga os passos de lá para:
1. ligar o MCP no Studio;
2. ligar o Studio ao Claude: no app, na aba Code, ou no terminal com `claude mcp add`, como a página mandar.

**O que o Claude precisa conseguir fazer**, e que o MCP antigo fazia (confira se o novo tem tudo):

| Ação | Para quê | Se faltar |
|---|---|---|
| Rodar código Luau no place | construir o mapa, pôr o episódio e o diretor, vestir o elenco | você cola o código na Command Bar |
| Ler a Saída (Output) | registro de tempos (trava 4), conferir erros | o arquivo de log do Roblox ou o tempo planejado |
| Dar Play e parar | ensaio e tomada | você aperta Play e Stop |
| Saber se está em Play ou parado | não começar a gravar no meio de um Play | o Claude pergunta a você |
| Colocar modelo da loja | preencher os lugares vazios do mapa e vestir o elenco | você arrasta da Toolbox |

**Conferência:**
1. Com o Studio aberto e o MCP ligado, peça ao Claude: "liste as ferramentas do Roblox Studio".
2. Peça: "rode `print(workspace.Name)` no Studio". A resposta deve trazer `Workspace`.
3. Anote na seção 7 a versão do Studio e as ferramentas que apareceram.

**Cuidados:** o MCP lê e muda o place aberto.
- Trabalhe só com o place `BloxAnimator - Mapa` aberto.
- Mantenha cópia do place: File → Save to File, antes de mudanças grandes.
- Publicar o place no Roblox só com a sua autorização.

---

## 3. Bibliotecas de animação (Luau)

**Nenhuma é necessária** (decisão de 14/12/2026). O diretor de cena (`studio/Diretor.luau`) já faz sozinho, com código
nosso:
- as molas e as curvas;
- o tremor de câmera;
- o travelling;
- a respiração.

Vai para o place só o que está em `studio/` (guia 08, seção 8.2).

Ficam como opção, se um dia faltar algo, sempre em `studio/vendor/<nome>/`, numa versão fixa, com a licença ao lado e
lidas antes:

| Biblioteca | Para quê | Licença |
|---|---|---|
| [fraktality/spr](https://github.com/fraktality/spr) | molas mais elaboradas (capa, pompom) | MIT |
| [luaupawed/roblox-movement-system](https://github.com/luaupawed/roblox-movement-system) | só o `FootIK`: pé R6 preso em degrau e rampa | MIT (fase inicial) |

**Conferência da produção** depois de clonar o repositório:

```powershell
py -3.12 -m unittest discover -s montagem/testes
```

Os 36 testes têm de passar.

---

## 4. Plugins de animação (todos grátis)

O Moon Animator 2 não será comprado (decisão de 14/12/2026). O que o substitui está no
[04-sonoplastia-e-animacao.md](04-sonoplastia-e-animacao.md), seção 6.

| Plugin | Onde instalar | Para quê |
|---|---|---|
| **Roblox Animations Importer / Exporter** (Cautioned), parte do Studio | loja de criadores, item **16708835782** ("Blender-Animations-ultimate-edition") | leva o personagem para o Blender e traz a animação de volta, com sincronização ao vivo |
| **Roblox Animations Importer / Exporter** (Cautioned), parte do Blender | Blender → Preferências → Extensões, ou o zip da página de versões do [GitHub](https://github.com/Cautioned/Blender-Animations-Plugin/releases) (v3.1.3) | o mesmo, do lado do Blender: painel "RBXMonkey" na barra lateral (tecla N) |
| **Captura de animação e de rosto** | já vem no Studio: File → Beta Features → ligar a criação de animação por vídeo e a captura de rosto | a base realista dos movimentos |
| **Apex Animator** (opcional) | loja de criadores, depois de conferir no fórum do Roblox que continua grátis | ajuste fino dentro do Studio, com IK, física e rosto |

**Ligação entre o Blender e o Studio:**
- O plugin do Cautioned conversa pela porta **31337**, só dentro do computador.
- O plugin do Studio pede permissão de rede na primeira vez: aceite só para `localhost`.
- O firewall não precisa abrir nada para fora.

**Fora:**
- cópias "grátis" ou "crackeadas" do Moon Animator;
- o Moonlite;
- o Blender MCP, por causa da telemetria;
- plugins de sites estranhos;
- pacotes de "skills" de IA sem revisão.

---

## 5. Controle remoto do OBS (para ligar e desligar a gravação)

1. No OBS: **Ferramentas → Configurações do servidor WebSocket**.
2. Marque **Ativar servidor WebSocket**, deixe a porta **4455** e marque **Ativar autenticação**.
3. Clique em **Gerar senha** e copie a senha.
4. No Windows: Iniciar → "variáveis de ambiente" → **Editar as variáveis de ambiente para sua conta** → **Novo**:
   - nome: `OBS_WS_SENHA`;
   - valor: a senha copiada.
5. Feche e abra o Claude, para ele enxergar a variável nova.

O `obs_controle.py` lê a senha dessa variável. **Você** cola a senha: o Claude nunca vê nem digita a senha. O servidor
atende só este computador. Não abra a porta 4455 no roteador nem no firewall para a internet.

---

## 6. Ajustes do computador antes de gravar

| Onde | Ajuste | Por quê |
|---|---|---|
| Windows | **Modo de Jogo** ligado e o plano de energia em **Alto desempenho** | o Studio não perde velocidade no meio da tomada |
| Windows | **Não perturbe** ligado | notificação não aparece na gravação |
| Studio | Os ajustes da seção 3 do [05-camera-efeitos-e-gravacao.md](05-camera-efeitos-e-gravacao.md) (qualidade gráfica manual no máximo, iluminação Future) | imagem igual em todas as tomadas |
| OBS | Abrir sempre pelo atalho "OBS - Shorts Vertical" | perfil certo: 2160×3840, 60 quadros, sem áudio |
| Disco | Pelo menos 50 GB livres no SSD | uma tomada de 1 min em 4K com qualidade alta ocupa alguns GB |

---

## 7. Registro das versões instaladas

Preencha ao instalar. Atualizar qualquer item pede um novo teste de sincronia (o EP000 do guia 08).

| Item | Versão | Data | Observação |
|---|---|---|---|
| Driver NVIDIA | 621.01 (Windows: 32.0.16.2101) | 14/12/2026 | já estava instalado; não conferido se é o ramo "Studio" |
| Virtual Display Driver | 26.12.3 (MttVDD) | 14/12/2026 | zip só do driver, sha256 conferido, instalado com "pode" do dono; tela virtual 2160x3840 à direita da principal: é onde o Studio fica na renderização quadro a quadro |
| Git | 2.56.1.windows.2 | 14/12/2026 | winget `Git.Git` |
| Python | 3.12.10 | 14/12/2026 | já estava instalado |
| FFmpeg | 9.1 (full_build) | 14/12/2026 | já estava instalado |
| OBS Studio | 33.0.3 | 14/12/2026 | já estava instalado; perfil "Shorts Vertical" instalado pelo script |
| Roblox Studio | 0.750.0.7502041 | 14/12/2026 | já estava instalado; place em `Documentos\BloxAnimator\BloxAnimator - Mapa.rbxl`; Editor Quality Level 21; sem "Technology": LightingStyle Realistic + PrioritizeLightingQuality |
| MCP do Studio (ferramentas que apareceram) | o que vem no Studio 0.750 | 14/12/2026 | roda Luau, lê a Saída, Play/Stop, foto da tela, salvar, colocar e buscar modelo da loja; não mexe em `Lighting.Technology` |
| Blender | 5.3.1 | 14/12/2026 | winget `BlenderFoundation.Blender` |
| Plugin do Cautioned, parte do Blender | 3.1.3 (RBXMonkey) | 14/12/2026 | zip `rbx_anims_v3.1.3.zip` da página de versões do GitHub, sha256 `83b4d296…7a9f2f` conferido; instalado com `blender --command extension install-file -r user_default -e`; liga sem erro e mostra o painel "RBXMonkey" |
| Plugin do Cautioned, parte do Studio | item 16708835782 (atualizado na loja em 09/10/2026) | 14/12/2026 | o dono pôs no inventário pela loja (conta "CAUTlONED", a mesma do README oficial); instalado pela Caixa de ferramentas → Inventário → Meus plugins; ligação pela porta 31337 conferida em 14/12/2026 (o dono aceitou o pedido de rede do Studio) |
| yt-dlp | 2026.12.12 | 14/12/2026 | winget `yt-dlp.yt-dlp` com "pode" do dono; só para baixar o áudio das referências para estudo (pasta `Vídeos\Shorts\referencias`, fora do git) |
| Apex Animator (se usar) | | | |

---

## 8. Primeira vez no computador novo (o que o Claude faz com você)

1. Confere as seções 1 a 5, item por item, e preenche a seção 7.
2. Abre o place, roda o `ConstruirMapa` pelo MCP e conta o que entrou. Você olha o mapa e aponta o que ajustar.
3. Preenche os lugares vazios do mapa com modelos da loja ([07-mapa-de-animacao.md](07-mapa-de-animacao.md), seção 4).
4. Busca os rostos e as roupas do elenco na loja ([02-elenco.md](02-elenco.md)). Essa parte está pausada até agora, por
   causa do bloqueio deste computador de trabalho.
5. Grava o **EP000** (teste de sincronia) e só segue se passar.
6. Grava o **piloto de 15 s** do EP001 e compara com as referências.
