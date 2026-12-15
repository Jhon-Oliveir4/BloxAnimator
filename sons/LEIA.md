# Biblioteca de sons

**Os sons são gerados por script** (`montagem/gerar_sons.py`), então nada é baixado e tudo é nosso, sem licença de
terceiros. Com a semente fixa, qualquer computador gera exatamente os mesmos arquivos. Por isso os `.wav` não vão para o
git: só este arquivo e o gerador.

No computador de gravação, uma vez (e de novo quando o gerador mudar):

```powershell
py -3.12 montagem/produzir.py sons
```

O comando gera os arquivos e mede o ataque de cada um (`sons/sons.json`).

## O que tem (27 sons, 92 arquivos)

| Pasta | Camada | Sons |
|---|---|---|
| `impacto/` | efeito (pico -6 dBFS, entra 1 quadro antes) | `tombo`, `revelacao` ("tum" grave), `tapa_testa`, `brilho_heroi`, `bonk`, `boing`, `pof` |
| `movimento/` | movimento (pico -14 dBFS, entra 5 quadros antes) | `whoosh_curto`, `whoosh_forte` |
| `passo/` | passo (pico -26 dBFS) | `madeira`, `piso`, `grama`, `tapete` (6 variações cada), `aterrissa`, `batida_pe` |
| `objetos/` | objeto (pico -16 dBFS) | `almofada`, `porta_batida`, `clique` |
| `interface/` | interface | `notificacao`, `erro`, `pop` |
| `ambiente/` | ambiente (contínuo, em loop) | `casa_dia`, `quintal`, `noite` |
| `musica/` | música (em loop, abaixa 8 dB na fala) | `leve`, `suspense`, `epica` |

Os sons curtos têm 4 variações (`tombo_1` … `tombo_4`). O compilador sorteia uma delas sem repetir a anterior.

## Para acrescentar ou trocar

- **Som novo gerado:** uma função no `CATALOGO` do `gerar_sons.py`. O teste confere se todo som usado nos roteiros e na
  biblioteca de animação existe.
- **Som de banco gratuito** (porta realista, água, multidão): ponha o arquivo na pasta da categoria, com o mesmo padrão de
  nome, e registre a origem e a licença num `sons/LICENCAS.md`. Baixar só com a autorização do dono (docs/04, seção 1).

## Memes e música de fora (14/12/2026)

Baixados com o "pode" do dono para deixar o som igual ao das referências (estudo: guia 04, seção 1). Os arquivos ficam
só no computador de gravação (`sons/memes/`, `sons/musica/km_*.wav`, fora do git).

- **Memes (`sons/memes/`, 66 arquivos):** do myinstants.com (categoria "sound effects/us" e busca por nome), escolhidos
  pelo dono e pela análise das referências. São trechos enviados por usuários, **sem licença declarada**: o risco de
  reclamação de direitos é do dono, que escolheu usar. Os mais usados pelo @Mashles27 (achados por comparação de forma de
  onda em 4 de 4 vídeos): `vine_boom`, `huh`, `rizz`, `credito_social`; também `escorregao` e `pop`.
- **Música (`sons/musica/km_*.wav`, 10 faixas):** Kevin MacLeod, incompetech.com, licença **CC BY 4.0**. Exige crédito na
  descrição de todo vídeo que usar: `Music: "<nome da faixa>" Kevin MacLeod (incompetech.com), Licensed under Creative
  Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/`. Faixas: Monkeys Spinning Monkeys
  (`km_macacos`), Sneaky Snitch (`km_dedo_duro`), Fluffing a Duck (`km_pato_fofo`), Investigations, Run Amok, Scheming
  Weasel faster, Pixelland, Local Forecast - Elevator, Merry Go, Hitman.
- **Volume (medido nas referências com `ebur128`):** @YourNoobDude -11,7 LUFS com música constante (faixa 0,7 LU);
  @StreenMann -9,6; @Mashles27 -17 a -18. Nosso padrão passou de -14 para **-12 LUFS**, música mais alta (-9 dBFS de
  pico) e bipes de voz mais baixos (-18), em `montagem/estilo.json`.

## Áudio original de referência (episódio BANANA, 14/12/2026)

- **`sons/referencia/banana_original.wav`** (fora do git): o áudio do short de referência "deixa eu comer minha banana em
  paz" (YouTube, baixado com yt-dlp com o "pode" do dono), cortado de 0 a 20,0 s, sem a vinheta do fim (20,4 s). A única
  mudança é um limitador de picos (`alimiter=limit=0.5`). Sem ele, o volume não chega a -12 LUFS sem estourar no grito
  final. O episódio é **dublado** com esse áudio, sem nenhum som nosso e sem música (pedido do dono).
- **Direitos:** o áudio é do criador do vídeo original, **sem licença**. Postar com ele pode gerar reclamação de direitos
  ou bloqueio do áudio. A escolha e o risco são do dono.
- **Sons novos em `sons/memes/` (não usados no BANANA):** `cao_choro`, `cao_latido`, `squish`, `nom_nom`,
  `gemido_cachorro`, `splat`, `cao_choramingo` e `gemido_cao_1` a `gemido_cao_9` (trechos de um gemido de cachorro),
  todos do myinstants, sem licença declarada, como os outros memes.

