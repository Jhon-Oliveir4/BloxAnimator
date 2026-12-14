# Biblioteca de sons

Os arquivos de som ficam só no computador de gravação (não vão para o git). A primeira pasta é a categoria, que decide o
volume (docs/04, seção 3):

| Pasta | Camada | Exemplos de nome no roteiro |
|---|---|---|
| `impacto/` | efeito (pico -6 dBFS, entra 1 quadro antes) | `impacto/tombo`, `impacto/revelacao`, `impacto/tapa_testa`, `impacto/brilho_heroi` |
| `movimento/` | movimento (pico -14 dBFS, entra 5 quadros antes) | `movimento/whoosh_curto`, `movimento/whoosh_forte` |
| `passo/` | passo (pico -26 dBFS) | `passo/madeira`, `passo/grama`, `passo/aterrissa`, `passo/batida_pe` |
| `objetos/` | objeto (pico -16 dBFS) | `objetos/almofada`, `objetos/porta_abre` |
| `ambiente/` | ambiente (contínuo, entra em 0,5 s) | `ambiente/casa_dia` |
| `musica/` | música (abaixa 8 dB na fala) | `musica/leve` |
| `interface/` | interface | `interface/notificacao` |

Variações: `tombo_1.wav`, `tombo_2.wav`... viram o som `impacto/tombo`, e o compilador sorteia sem repetir.

Depois de pôr ou trocar arquivos: `python montagem/preparar_sons.py`. Cada arquivo de fora vai no `LICENCAS.md` com a
origem e a licença (docs/04, seção 1).
