# Métricas, agenda de envios e publicação

O ciclo depois que o vídeo está pronto: **medir → aprender → planejar → publicar → medir de novo**. Tudo fica na pasta
[`metricas/`](../metricas/) e roda pelo `montagem/produzir.py`.

| Peça | O que faz |
|---|---|
| `metricas/dados.py` | Lê as planilhas exportadas (CSV ou XLSX, em português ou inglês) |
| `metricas/colunas.json` | Os apelidos dos cabeçalhos de cada plataforma; acrescente um nome novo aqui, sem mexer no código |
| `metricas/analise.py` | Leads, CTR, gancho, retenção, fórmula do título, hashtags, horário, dia, duração, molde, elenco, testes, tendências e referências |
| `metricas/relatorio.py` | O relatório de melhorias e tendências e o pacote `para_o_claude.md` |
| `metricas/agenda.py` | A agenda de envios por demanda e as pastas prontas para publicar |
| `metricas/plano.json` | A demanda (vídeos por dia), as plataformas, os horários iniciais, os testes e as metas |
| `metricas/referencias.json` | Dados públicos dos 4 canais de referência (160 vídeos, coletados em 14/12/2026) |
| `metricas/publicados.json` | O registro do que foi publicado: título, hashtags, horário e teste usados |

---

## 1. O que cada número quer dizer

| No relatório | De onde vem | Para que serve |
|---|---|---|
| **Ficaram para assistir** | YouTube ("Stayed to watch") | O gancho: quantos não deslizaram no começo |
| **CTR** | YouTube (quando o vídeo aparece com miniatura) | Se o título e a primeira imagem fazem clicar |
| **Retenção** | % média assistida (ou tempo médio ÷ duração) | Se o meio segura |
| **Até o fim** | TikTok e outros | Se a virada vale a espera |
| **Leads** | novos seguidores e visitas ao perfil por mil visualizações | Quem vira público fiel |
| **Nota geral (0 a 100)** | junta tudo acima, dentro de cada plataforma | O ranking dos vídeos |

**Regras para não se enganar:**
- Vídeo com **menos de 48 h** fica fora: os números ainda estão subindo.
- Um grupo (uma fórmula, um horário, uma hashtag) só entra na comparação com **3 vídeos ou mais**.
- Com menos de 10 vídeos por plataforma, o relatório marca tudo como **tendência**, não conclusão.
- Um teste só tem vencedor com **5 vídeos por braço** e **15 % de diferença**.

---

## 2. O que as referências ensinaram (14/12/2026, 160 vídeos públicos)

- **Horário fixo:** cada canal publica sempre no mesmo horário de Brasília (@Mashles27 às 20h em 40 de 40 vídeos,
  @StreenMann às 18h e quase sempre na sexta, @v1tin às 12h, @YourNoobDude às 10h). O público aprende a hora.
- **Hashtags:** quase todos usam `#roblox #robloxanimation`, e muitos usam `#shorts`. Limites atuais: o YouTube mostra até 3
  junto do título; TikTok e Instagram aceitam no máximo 5.
- **Títulos:** os que mais renderam são curtos e de situação ("Ladies First", "Let Bro Eat His Beans") ou "When …" com uma
  situação que todo mundo viveu.
- **Duração:** quem mais cresce fica entre 15 e 45 s; o @v1tin, com narração, vai a 2 min.
- **Não existe teste A/B de título em Shorts** no YouTube (o "Test & Compare" é só para vídeo longo). Por isso o nosso teste
  alterna a fórmula entre episódios e compara os grupos.
- Estudos de 2026 (Buffer, Sprout Social): Shorts rendem mais no fim da tarde e à noite, e sexta, sábado e quinta são os
  melhores dias. No TikTok, o melhor horário é das 14h às 18h no fuso do público. Os Reels rendem mais à noite.
  Viram os horários iniciais do `plano.json`, até os nossos dados falarem.

O relatório recalcula tudo isso a cada rodada (seção 8). Para atualizar os dados, peça ao Claude: "atualize as
referências". Ele coleta de novo só páginas públicas e só guarda título, visualizações, data, duração e hashtags.

---

## 3. O roteiro ganha um bloco `publicacao`

```json
"publicacao": {
  "molde": "POV",
  "titulos": ["POV: you sat on Dad's remote", "When Dad can't find the remote", "Dad vs the remote"],
  "descricao": "Who hid it? Snuffles strikes again",
  "hashtags": ["#funny", "#relatable"],
  "pergunta": "Who hides the remote in your house?",
  "gancho": "impacto logo de cara",
  "prioridade": 10
}
```

- `titulos`: de 2 a 3 candidatos, cada um com uma fórmula. A agenda escolhe pela fórmula que mais rende ou pelo teste.
- `gancho`: opcional. Sem ele, o módulo deduz pelo primeiro 1,5 s do roteiro (impacto, reação, pergunta, fala, calma).
- `prioridade`: o menor número sai primeiro (padrão 50).
- Episódio sem o bloco `publicacao` não entra na agenda.

---

## 4. O ciclo da semana

1. **Exportar as planilhas** de cada plataforma para `metricas/entrada/<plataforma>/`:
   - YouTube Studio → Análises → Modo avançado → Exportar (CSV);
   - TikTok Studio, no computador → Análises → Baixar dados;
   - Instagram: Meta Business Suite → Insights → Conteúdo → Exportar. A Meta pode exigir assinatura (Meta One) para
     exportar. Sem ela, fique só com YouTube e TikTok.

   O Claude pode fazer isso no navegador do computador de gravação, com as contas já logadas, depois do seu "pode baixar".
   Essa pasta não vai para o git.
2. `py -3.12 montagem/produzir.py metricas` → `saida/metricas/relatorio.md`, `para_o_claude.md` e `videos.csv`.
3. O Claude lê o `para_o_claude.md` e escreve os títulos, a descrição, as hashtags, a pergunta e as ideias novas nos
   roteiros (bloco `publicacao`). Também ajusta os testes do `plano.json`.
4. `py -3.12 montagem/produzir.py agenda` → uma pasta por envio em `envios/`, com o vídeo, o `publicar.txt` e o
   `publicar.json`.
5. **Publicação:**
   - o Claude mostra o lote ("amanhã: EP003 às 12h30 no YouTube…");
   - com o seu **"pode publicar"**, ele sobe cada vídeo no navegador e deixa **agendado** no horário, no próprio
     agendador da plataforma;
   - depois de cada um, roda `produzir.py publicado envios/<pasta> --id <id do vídeo>`.
6. Na semana seguinte, o ciclo recomeça do passo 1.

**Demanda:** mude `videos_por_dia` e `dias` no `plano.json` (por exemplo: 2 por dia, 7 dias). A agenda respeita 4 h entre
dois envios na mesma plataforma, e 20 % dos dias testam um horário novo.

---

## 5. Público e marcação "feito para crianças"

Decisão do dono em 14/12/2026: o canal é de **público geral** (adolescentes e adultos), então os vídeos vão como **"não é
feito para crianças"** (guia 01, seção 6), com comentários, sininho e anúncio normal. Isso fica em
`plano.json → plataformas → feito_para_criancas`. Se um vídeo for marcado como feito para crianças, a agenda tira a
pergunta fixada, porque os comentários ficam desligados.

---

## 6. Não verificado

- **Nomes das colunas:** os de cada plataforma vieram de guias de terceiros, não de uma exportação real. Na primeira
  exportação, o relatório lista as colunas que não reconheceu. Acrescente os nomes delas em `colunas.json`.
- **Exportação do Instagram:** não sabemos se ela traz retenção. Talvez só alcance, curtidas e seguidores.
- **Metas iniciais** (70 % ficaram, 80 % de retenção, 2 seguidores por mil, 5 % de CTR): são pontos de partida, a ajustar
  com os primeiros 20 vídeos.
- **Publicação pelo navegador:** ainda não foi feita. A primeira vez é acompanhada pelo dono.
