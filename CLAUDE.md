# CLAUDE.md — BloxAnimator

Animações curtas em Roblox (TikTok, Reels e Shorts) para o público de 10 a 14 anos. Comece pelo [README.md](README.md). O
fluxo de produção está em [docs/08-fluxo-gravacao-e-edicao.md](docs/08-fluxo-gravacao-e-edicao.md) e a instalação do
computador de gravação em [docs/09-instalacao-pc-de-gravacao.md](docs/09-instalacao-pc-de-gravacao.md).

## Regras

1. **Fale com o dono em português simples**, com o resultado antes do detalhe. Diga sempre o que **não** foi verificado.
2. **Commit, push, PR e merge só com o "pode" do dono**, a cada vez. O trabalho vai num ramo novo, e a junção ao main é
   feita por PR. No texto do PR, nunca escreva um `@nome` solto.
3. **Registro:** cada rodada de trabalho ganha uma entrada no topo do [TASKS.md](TASKS.md), com o pedido, o que foi feito,
   o que foi verificado e o que ficou pendente.
4. **Antes de criar qualquer etapa, veja como as referências fazem** (@YourNoobDude, @Mashles27, @StreenMann, @v1tin).
5. **Nada de dublagem:** os personagens falam em bipes. Todo o som entra na montagem; na gravação, o Studio fica mudo.
6. **Sincronia:** um roteiro, um relógio, uma tomada (guia 08). Ninguém ajusta o tempo de som à mão: muda-se o roteiro ou
   a regra do compilador.
7. **Cenário:** por código, só blocos e chão. Objetos, roupas, cabelos e rostos vêm prontos da loja do Roblox, de
   preferência da conta oficial do Roblox. Luz contida: sem neon e com brilho estourado quase nulo.
8. **Conteúdo seguro para crianças:**
   - no máximo 3 clarões por segundo, nunca vermelho forte piscando;
   - nada que a criança possa imitar com perigo;
   - ninguém é humilhado pela aparência;
   - nenhuma música com dono.

## MCP do Roblox Studio

- Trabalhe só no place `BloxAnimator - Mapa`. Antes de uma mudança grande, salve uma cópia (File → Save to File).
- **Publicar o place no Roblox** (File → Publish) só com a autorização do dono.
- Todo modelo da loja passa pela limpeza do construtor (`Mobiliar`), que tira os scripts, mesmo os que você colocou.
- Depois de dar Play, sempre pare o Play no fim. Leia a Saída para conferir erros e o registro de tempos.

## Segredos e instalação

- **Senhas nunca passam pelo Claude:** a senha do OBS fica na variável `OBS_WS_SENHA`, que o dono cola.
- **O login no Roblox e em qualquer site é do dono.**
- **Baixar ou instalar** qualquer coisa só com o "pode" do dono, com versão fixa e anotada no guia 09, seção 7. Biblioteca
  de terceiros é lida antes de entrar.
- Vídeos, áudios gerados e places (`.rbxl`) não entram no repositório (`.gitignore`).
