# Histórico do FASTFOOD (dezembro de 2026)

| Versão | Como foi feita | Resultado |
|---|---|---|
| v1 (9:16) | DaVinci + script Lua, voz do Windows | **Reprovada**: enquadramento ruim, narração baixa, voz ruim, gameplay estranha |
| — | Tentativa de girar o monitor para gravar em pé | **Reprovada**: "grave normal e faça o vertical na edição". Script de girar apagado |
| v2 teste | `montar_v2.py`: vertical com fundo desfocado, ducking | serviu de base |
| v3 (9:16, 31 s) | `montar_v3.py` + voz Antonio (edge-tts), tomadas novas do lobby, transições, zoom, títulos com pop | **Aprovada** |
| Trailer (16:9, 48 s) | `montar_trailer.py` + trilha original, cortes na batida, cartelas | entregue |
| Trailer sem textos | `montar_trailer.py --sem-texto`, final no voo da rua (sem menus) | para o site do jogo |

## Pedidos que viraram regra

- Público de 5 a 20 anos; estilo TikTok: fluido, engraçado, gatilhos para jogar, "link nos comentários".
- "Efeitos de câmera, cinematic, moderno e fluido, sem cortes errados, foco na qualidade."
- Nada de girar a tela: gravar em paisagem e compor o vertical.
- A janela marrom "[Server] problems" do Studio **nunca** pode aparecer no vídeo.
- Tudo de graça: nada de ferramenta paga.
- Trailer do site: sem textos, só gameplay e cenas de cinema.

## Cortes errados que foram consertados

- Título partido no meio da palavra ("RE / STAURANTE"): quebra só entre palavras.
- Tela de fila com interface no meio do trailer: trocada pelo salão aberto.
- Quadro escuro da Taverna antes do final: corte movido.
- Escurecido final em degrau: virou rampa de 0,6 s.
- Tomadas da câmera: Hall começava atrás dos guarda-sóis, Votação perto demais, Rua atravessava o personagem (todas ajustadas no `TrailerCameraController`).

## Pendências / ideias

- Gravar de novo uma partida no Le Garfou **até a tela de vitória**, com a câmera de trailer (a gravação nova não tem vitória).
- Ajustar as tomadas Mezanino e Mesa para os outros mapas.
- O nome FASTFOOD é provisório: veja [07-direitos-e-cuidados.md](07-direitos-e-cuidados.md). Para trocar no trailer, mude `NOME_DO_JOGO` em `montar_trailer.py`.
