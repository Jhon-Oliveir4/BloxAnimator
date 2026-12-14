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
