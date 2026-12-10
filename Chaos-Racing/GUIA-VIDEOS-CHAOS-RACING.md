# Vídeos de anúncio do Chaos Racing: guia de produção

Ferramentas, todas gratuitas:
**OBS Studio** (grava) → **DaVinci Resolve 21** (edita) → **AutoSubs** (legenda automática animada dentro do Resolve).

---

## 1. Gravar (OBS, já configurado)

- Abra pelo atalho **"OBS - Chaos Racing"** na área de trabalho. Ele já abre com o perfil e a cena certos e com o *replay* ligado.
- Configuração: 1920×1080, 60 fps, placa de vídeo (NVENC da RTX 3060), MP4. Captura só a janela do Roblox, com o som do jogo.
- Os arquivos vão para **`Vídeos\Chaos Racing Gravacoes`**.

| Tecla | Ação |
|---|---|
| **F9** | Salva os **últimos 30 segundos** (use sempre que acontecer algo épico) |
| **F10** | Inicia/para gravação longa |
| **F8** | Liga/desliga o replay buffer |

> Tela preta? Clique duas vezes na fonte "Roblox" e escolha a janela do Roblox manualmente.

## 2. Editar no DaVinci Resolve

### Criar o projeto (1 clique)
Abra o Resolve → crie ou abra qualquer projeto → menu **Workspace → Scripts → Chaos Racing - Novo Projeto 9x16**.
O script cria:
- projeto **1080×1920, 60 fps** (vertical para TikTok, Shorts e Reels);
- pastas *01 Gameplay* (já com as gravações do OBS importadas), *02 Musica e SFX*, *03 Logos e Artes* e *04 Legendas*;
- a timeline **"Anuncio 01 - 9x16"**;
- o preset de exportação **"Chaos Racing - TikTok 9x16"**, que salva em `Vídeos\Exportados Chaos Racing`.

### Página Cut: a mais rápida para vídeo curto
- **Source Tape**: passe por todas as gravações e marque com **I** (entrada) e **O** (saída) só os trechos bons.
- **Smart Insert / Append** joga o trecho na timeline. Corte a cada 1 ou 2 segundos.
- O gameplay 16:9 entra preenchendo a tela vertical. Em **Inspector → Transform** ajuste *Zoom* e *Position* para manter o carro no centro.

### Efeitos que dão "cara de anúncio de game"
| Efeito | Como fazer no Resolve |
|---|---|
| **Zoom-punch** no impacto | Inspector → Zoom: keyframe 1.0 → 1.25 em ~4 frames e volta |
| **Tremor** na batida | Effects → *Camera Shake* (Resolve FX, grátis) |
| **Câmera lenta** no clímax | Clique direito no clipe → *Retime Controls* → 50% ou 25% (use *Optical Flow*) |
| **Speed ramp** | Retime Curve: rápido → lento → rápido |
| **Flash branco** | Transição *Dip to Color* (branco), 2 a 3 frames |
| **Texto de gancho** | Titles → **Text+**, fonte *Luckiest Guy* ou *Lilita One*, branco com contorno preto (aba *Shading*) |
| **Sons de efeito** | Arraste para a pasta *02 Musica e SFX* (*vine boom*, *whoosh*, risada) |

## 3. Legendas automáticas: AutoSubs

O Resolve gratuito **não** tem a legenda automática da IA, que é exclusiva do Studio pago. O **AutoSubs** resolve isso: é grátis, de código aberto, roda local com o Whisper, entende português e faz legenda **palavra por palavra animada**.

1. Abra o app **AutoSubs** (menu Iniciar).
2. No Resolve: **Workspace → Scripts → AutoSubs** (uma vez por sessão).
3. No AutoSubs: idioma **Português**, modelo *small* ou *medium*, estilo **word-by-word**, e envie para a timeline.
4. Estilo recomendado: fonte grossa (*Luckiest Guy*, *Bangers*, *Anton*), **branca com contorno preto**, palavra-chave em **amarelo**, no terço inferior, fora da área dos botões do TikTok.

## 4. Fórmula do vídeo (15 a 30 s)

| Tempo | O que mostra | Dica |
|---|---|---|
| **0–2 s: GANCHO** | O momento mais caótico **primeiro** | Nada de logo nem "oi gente". Texto grande: *"NINGUÉM ESPERAVA ISSO 😱"* |
| **2–20 s: MOMENTO** | 2 a 4 cortes rápidos de ação | Zoom-punch, tremor, câmera lenta no clímax |
| **20–27 s: PAGAMENTO** | Vitória, troll, fail engraçado | Som de efeito forte |
| **Final: CTA** | *"Procura **CHAOS RACING** no Roblox"* | Feche com uma pergunta: *"Qual carro é o melhor?"* |

- Nome do jogo fixo no mesmo lugar em todo vídeo (ex.: topo central).
- O vídeo precisa funcionar **sem som**: a legenda conta a história.
- Edição demais atrapalha. Gancho forte vale mais que efeito bonito.
- Do mesmo clipe, exporte **3 versões com ganchos diferentes** e veja qual performa.

**Ideias:** "POV: você entrou no Chaos Racing" · "Top 3 batidas da semana" · Fail × Win em tela dividida · teaser de atualização (o novo no 1º segundo) · reação com facecam · desafio *"Dá pra ganhar sem frear?"*

## 5. Exportar e postar
- Página **Deliver** → preset **Chaos Racing - TikTok 9x16** → *Add to Render Queue* → *Render All*.
- Poste o mesmo vídeo no TikTok, no YouTube Shorts e no Instagram Reels.
- 1 post por dia (ou mais) na fase de teste. Sons em alta duram cerca de 3 a 7 dias.
- Hashtags: #roblox #robloxbrasil #chaosracing #jogosroblox
