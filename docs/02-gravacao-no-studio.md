# Gravação no Roblox Studio

## Preparar

- O código do jogo vem do repositório `rea-devtest` pelo Script Sync. **Uma sessão de Play não recarrega código**: depois de mudar um script, pare e dê Play de novo.
- Em todo Play podem aparecer o tutorial (botão PULAR e confirmar) e a recompensa diária (fechar). O cliente leva ~30 a 40 s para carregar.
- Deixe a janela do jogo o maior possível. O emulador de celular do Studio fica pequeno demais: não use.
- O OBS grava a cena **"Roblox Studio (jogo)"** em `Vídeos\Anuncios\FASTFOOD\Gravacoes` (perfil em `_Config-OBS`, instale com `_Config-OBS\atualizar-cenas-obs.ps1`). Atalho: F10 inicia/para.
- Com dois monitores: OBS num, Studio no outro. **Clique dentro do jogo antes de apertar teclas**, senão elas vão para o OBS.

## Câmera de trailer (TrailerCameraController no rea-devtest)

| Tecla | Ação |
|---|---|
| 9 | próxima tomada |
| 8 | tomada anterior (desligada → última, a 10) |
| 7 | esconde/mostra a interface do jogo |
| 0 | desliga a câmera de trailer |
| 6 | caixa de problemas |

| # | Tomada | O que mostra |
|---|---|---|
| 1 | Arco | arena inteira, aberta |
| 2 | Mezanino | os chefs lá em cima |
| 3 | Prato | close no prato caindo |
| 4 | Mesa | a mesa e os clientes |
| 5 | Chef | close no seu chef |
| 6 | Drone | voo pela arena |
| 7 | Rua | voo pela rua do lobby até a votação (14 s) |
| 8 | Hall | aproximação do Hall da Fama (10 s) |
| 9 | Votação | travelling pelas janelas dos mapas (12 s) |
| 10 | Jogador | câmera atrás do ombro seguindo o personagem |

As tomadas 7 a 9 são um movimento só (acelera, desacelera e para): grave cada uma inteira.
As tomadas 2 e 4 estão ajustadas para o mapa Le Garfou (Bistrô); em outros mapas (Taverna) ficam mal posicionadas.

Mesmo com a interface escondida, os botões do Roblox (canto superior esquerdo) aparecem: o recorte na montagem tira.

## Controles do jogo

Espaço solta o prato · Q abre o paraquedas · E escudo · W míssil · 1/2 escolhe o alvo.

## Lobby

Rua dos Sabores com o Hall da Fama numa ponta e o painel de votação na outra. Pisar num círculo "VOTE AQUI" vota no mapa; o painel mostra 3 mapas por vez (Le Garfou, Taverna, Neon Diner, S.S. Caldeirada, Vila Rabanada, Petit Garfou).

## Roteiro de uma boa gravação (~5 min)

1. Lobby: interface escondida (7), tomadas 7, 8, 9 inteiras; tomada 10 andando até um círculo.
2. Interface de volta, JOGAR, partida inteira alternando tomadas 1 a 6: soltar prato, abrir paraquedas, míssil, escudo.
3. **Não pare antes da tela de fim de partida** (vitória e XP): a gravação de 2026-12-09 20:53 ficou sem ela.
