"""Relatório de melhorias e tendências (Markdown) e o pacote de dados para o Claude escrever títulos, hashtags e ideias.

Saídas em saida/metricas/: relatorio.md, para_o_claude.md e videos.csv.
"""
from __future__ import annotations

import csv
import os

import analise as A

PLATAFORMA = {"youtube": "YouTube Shorts", "tiktok": "TikTok", "instagram": "Instagram Reels"}


def f(x, casas=1, pct=False):
    if x is None:
        return "—"
    if isinstance(x, float) and x >= 1000 and not pct:
        return f"{x:,.0f}".replace(",", ".")
    s = f"{x:.{casas}f}".replace(".", ",")
    return s + (" %" if pct else "")


def indice(x):
    if x is None:
        return "—"
    d = (x - 1) * 100
    return ("+" if d >= 0 else "") + f"{d:.0f} %".replace(".", ",")


# =====================================================================================================================
# Melhorias (regras com a prova ao lado)
# =====================================================================================================================
def melhorias(res: dict, metas: dict) -> list[dict]:
    saida = []
    plataformas = sorted({v["plataforma"] for v in res["videos"]})
    for plat in plataformas:
        lista = [v for v in res["videos"] if v["plataforma"] == plat]
        nome = PLATAFORMA.get(plat, plat)
        poucos = len(lista) < 10

        def regra(area, texto, prova, peso):
            saida.append({"plataforma": nome, "area": area, "texto": texto, "prova": prova, "peso": peso,
                          "tendencia": poucos})

        comp = {d: [r for r in res["comparacoes"][d] if r["plataforma"] == plat] for d in res["comparacoes"]}
        melhor = lambda d: next((r for r in comp[d] if (r.get("nota_indice") or 0) >= 1.15), None)  # noqa: E731
        pior = lambda d: next((r for r in reversed(comp[d]) if r.get("nota_indice") and r["nota_indice"] <= 0.85), None)  # noqa: E731

        for metrica, area, texto_baixo in (
            ("ficou_pct", "Gancho (primeiros 2 s)", "Muita gente desliza no começo. Abra com a reação ou o impacto já no 1º segundo e com o título explicando a piada."),
            ("ctr_pct", "CTR", "Pouca gente clica quando o vídeo aparece com miniatura. Teste a primeira imagem (rosto em choque em close) e títulos mais curtos."),
            ("retencao_pct", "Retenção", "O público sai no meio. Corte o plano mais longo, mantenha 1,5 a 3 s por plano e emende o fim no começo."),
            ("conclusao_pct", "Assistir até o fim", "Poucos chegam ao fim. Guarde a virada para os últimos 2 s e encurte a duração."),
            ("seguidores_por_mil", "Leads (novos seguidores)", "Os vídeos são vistos, mas pouca gente segue. Use série com personagem fixo ('part 2'), a pergunta fixada e o mesmo elenco reconhecível."),
        ):
            med = A.mediana(v.get(metrica) for v in lista)
            meta = metas.get(metrica)
            if med is not None and meta is not None and med < meta:
                regra(area, texto_baixo, f"mediana {f(med, 1)} contra a meta {f(meta, 1)} ({len(lista)} vídeos)", 3)

        for dim, area, frase_bom, frase_ruim in (
            ("formula", "Título", "Use mais a fórmula **{v}**", "Use menos a fórmula **{v}**"),
            ("gancho", "Gancho", "Abra mais vezes com **{v}**", "Evite abrir com **{v}**"),
            ("horario", "Horário", "Publique mais às **{v}**", "Evite publicar às **{v}**"),
            ("dia", "Dia", "Dê prioridade a **{v}**", "Evite **{v}**"),
            ("duracao", "Duração", "Faça mais vídeos de **{v}**", "Evite vídeos de **{v}**"),
            ("tamanho_titulo", "Título", "Títulos com **{v}** rendem mais", "Títulos com **{v}** rendem menos"),
            ("qtd_hashtags", "Hashtags", "Use **{v}** hashtags", "Não use **{v}** hashtags"),
            ("molde", "Roteiro", "O molde **{v}** puxa o canal", "O molde **{v}** está abaixo: pause por 2 semanas"),
        ):
            b, r = melhor(dim), pior(dim)
            if b:
                regra(area, frase_bom.format(v=b["valor"]), f"nota {indice(b['nota_indice'])} sobre a média, {b['n']} vídeos", 2)
            if r and (not b or r["valor"] != b["valor"]):
                regra(area, frase_ruim.format(v=r["valor"]), f"nota {indice(r['nota_indice'])} sobre a média, {r['n']} vídeos", 2)

        pers = [r for r in res["personagens"] if r["plataforma"] == plat and (r.get("nota_indice") or 0) >= 1.15]
        if pers:
            p = pers[0]
            regra("Elenco", f"**{p['valor']}** puxa a audiência: dê mais episódios e a série a ele",
                  f"nota {indice(p['nota_indice'])}, {p['n']} vídeos", 2)

        tags = [h for h in res["hashtags"] if h["plataforma"] == plat]
        boas = [h["hashtag"] for h in tags if (h.get("nota_indice") or 0) >= 1.15][:4]
        ruins = [h["hashtag"] for h in tags if h.get("nota_indice") and h["nota_indice"] <= 0.85][:4]
        if boas:
            regra("Hashtags", "Mantenha " + ", ".join(boas), "acima da média em 3 ou mais vídeos", 1)
        if ruins:
            regra("Hashtags", "Troque " + ", ".join(ruins), "abaixo da média em 3 ou mais vídeos", 1)

        for t in res["testes"]:
            if t["plataforma"] == plat and t["vencedor"]:
                regra("Teste", f"O teste **{t['teste']}** terminou: adote **{t['vencedor']}** e comece outro teste",
                      " × ".join(f"{b['braco']} (nota {f(b['nota'])}, {b['n']} vídeos)" for b in t["bracos"]), 3)

        for tend in res["tendencias"]:
            if tend["plataforma"] == plat and tend["variacao_views"] is not None:
                var = tend["variacao_views"]
                if var <= -0.2:
                    regra("Tendência", "As visualizações caíram nas últimas 2 semanas: volte à fórmula e ao molde que mais renderam e teste um tema novo das referências",
                          f"{indice(1 + var)} contra as 2 semanas anteriores", 3)
                elif var >= 0.2:
                    regra("Tendência", "As visualizações subiram nas últimas 2 semanas: mantenha o ritmo e o que mudou nesse período",
                          f"{indice(1 + var)} contra as 2 semanas anteriores", 1)

    ref = res.get("referencias") or {}
    nossas = {r["valor"] for d in ("formula",) for r in res["comparacoes"][d]}
    for r in (ref.get("dimensoes") or {}).get("formula", [])[:3]:
        if (r.get("indice") or 0) >= 1.1 and r["valor"] not in nossas and r["valor"] not in ("outro", "sem título"):
            saida.append({"plataforma": "todas", "area": "Referências", "peso": 2, "tendencia": True,
                          "texto": f"As referências rendem acima da média com **{r['valor']}** e nós ainda não testamos: coloque num teste",
                          "prova": f"{r['n']} vídeos de {r['canais']} canais, {indice(r['indice'])} sobre a mediana do canal"})
    saida.sort(key=lambda m: (-m["peso"], m["plataforma"]))
    return saida


# =====================================================================================================================
# Markdown
# =====================================================================================================================
def tabela(cab, linhas):
    out = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in linhas]
    return "\n".join(out)


def relatorio_md(res: dict, metas: dict, agenda_md: str | None = None) -> str:
    v = res["videos"]
    linhas = [f"# Relatório de métricas — {res['gerado_em']}", ""]
    if not v:
        linhas += ["Ainda não há vídeos com mais de 48 h nas planilhas de `metricas/entrada/`.", ""]
    total = len(v)
    linhas += [f"{total} vídeos analisados ({len(res['jovens'])} com menos de 48 h ficaram de fora)."]
    if 0 < total < 10:
        linhas += ["", "> **Poucos vídeos:** o que vem abaixo é tendência, não conclusão. As comparações só usam grupos com "
                   f"{A.MIN_GRUPO} ou mais vídeos."]
    linhas += [""]

    linhas += ["## 1. O que melhorar agora", ""]
    mel = melhorias(res, metas)
    if mel:
        for m in mel[:15]:
            marca = " *(tendência)*" if m["tendencia"] else ""
            linhas.append(f"- **{m['area']}** ({m['plataforma']}): {m['texto'].rstrip('.')}. _Prova: {m['prova']}._{marca}")
    else:
        linhas.append("- Nada ainda: faltam vídeos para comparar.")
    linhas += [""]

    linhas += ["## 2. Resumo por plataforma", ""]
    resumo = []
    for plat in sorted({x["plataforma"] for x in v}):
        l = [x for x in v if x["plataforma"] == plat]
        resumo.append([PLATAFORMA.get(plat, plat), len(l), f(A.mediana(x.get("visualizacoes") for x in l), 0),
                       f(A.mediana(x.get("ficou_pct") for x in l), 1, True), f(A.mediana(x.get("ctr_pct") for x in l), 1, True),
                       f(A.mediana(x.get("retencao_pct") for x in l), 1, True),
                       f(A.mediana(x.get("seguidores_por_mil") for x in l), 2),
                       f(A.mediana(x.get("visitas_por_mil") for x in l), 2)])
    linhas += [tabela(["Plataforma", "Vídeos", "Visualizações (mediana)", "Ficaram", "CTR", "Retenção",
                       "Seguidores por mil", "Visitas ao perfil por mil"], resumo) if resumo else "—", ""]
    linhas += [f"Metas iniciais (ajustáveis em `metricas/plano.json`): " +
               ", ".join(f"{A.NOMES.get(k, k)} ≥ {f(x)}" for k, x in metas.items()), ""]

    linhas += ["## 3. Leads: quem traz seguidores", ""]
    leads = sorted((x for x in v if x.get("seguidores_por_mil") is not None), key=lambda x: -x["seguidores_por_mil"])[:8]
    linhas += [tabela(["Plataforma", "Título", "Seguidores", "Por mil", "Visitas ao perfil"],
                      [[PLATAFORMA.get(x["plataforma"]), x["_titulo"][:60], f(x.get("seguidores"), 0),
                        f(x["seguidores_por_mil"], 2), f(x.get("visitas_perfil"), 0)] for x in leads]) if leads else "Sem dados de seguidores.", ""]

    linhas += ["## 4. Ranking (nota geral)", "",
               "A nota junta, dentro de cada plataforma: ficaram para assistir, CTR, retenção, até o fim, seguidores e "
               "compartilhamentos por mil, e visualizações.", ""]
    rank = sorted((x for x in v if x.get("nota") is not None), key=lambda x: -x["nota"])
    def linha_rank(x):
        c = x["_carac"]
        return [PLATAFORMA.get(x["plataforma"]), x["_titulo"][:55], f(x["nota"]), f(x.get("visualizacoes"), 0),
                f(x.get("ficou_pct"), 1, True), c["formula"], c.get("gancho") or "—"]
    cab = ["Plataforma", "Título", "Nota", "Visualizações", "Ficaram", "Fórmula", "Gancho"]
    linhas += ["**Melhores**", "", tabela(cab, [linha_rank(x) for x in rank[:5]]) if rank else "—", ""]
    if len(rank) > 5:
        linhas += ["**Piores**", "", tabela(cab, [linha_rank(x) for x in rank[-5:]]), ""]

    linhas += ["## 5. O que funciona (comparado com a mediana da plataforma)", ""]
    for dim, titulo in (("formula", "Fórmula do título"), ("gancho", "Gancho"), ("horario", "Horário"), ("dia", "Dia"),
                        ("duracao", "Duração"), ("tamanho_titulo", "Tamanho do título"), ("qtd_hashtags", "Quantidade de hashtags"),
                        ("papel_no_titulo", "Papel no título"), ("emoji", "Emoji"), ("molde", "Molde")):
        rows = res["comparacoes"][dim]
        if not rows:
            continue
        linhas += [f"**{titulo}**", "", tabela(["Plataforma", "Valor", "Vídeos", "Nota", "Ficaram", "Seguidores/mil", "Visualizações"],
                   [[PLATAFORMA.get(r["plataforma"]), r["valor"], r["n"], indice(r["nota_indice"]), indice(r["ficou_pct_indice"]),
                     indice(r["seguidores_por_mil_indice"]), indice(r["visualizacoes_indice"])] for r in rows]), ""]
    if res["personagens"]:
        linhas += ["**Personagens em cena**", "", tabela(["Plataforma", "Personagem", "Vídeos", "Nota", "Seguidores/mil"],
                   [[PLATAFORMA.get(r["plataforma"]), r["valor"], r["n"], indice(r["nota_indice"]), indice(r["seguidores_por_mil_indice"])]
                    for r in res["personagens"]]), ""]

    linhas += ["## 6. Hashtags", ""]
    linhas += [tabela(["Plataforma", "Hashtag", "Vídeos", "Nota", "Visualizações"],
                      [[PLATAFORMA.get(h["plataforma"]), h["hashtag"], h["n"], indice(h["nota_indice"]), indice(h["views_indice"])]
                       for h in res["hashtags"]]) if res["hashtags"] else "Ainda nenhuma hashtag com 3 vídeos.", ""]

    linhas += ["## 7. Testes", ""]
    if res["testes"]:
        for t in res["testes"]:
            linhas.append(f"- **{t['teste']}** ({PLATAFORMA.get(t['plataforma'])}): {t['situacao']}"
                          + (f", vencedor **{t['vencedor']}**" if t["vencedor"] else "") + ". "
                          + "; ".join(f"{b['braco']}: {b['n']} vídeos, nota {f(b['nota'])}" for b in t["bracos"]))
        linhas += ["", f"Um teste só tem vencedor com {A.MIN_TESTE} vídeos por braço e 15 % de diferença.", ""]
    else:
        linhas += ["Nenhum teste registrado ainda. A agenda cria os testes (seção 9).", ""]

    linhas += ["## 8. Tendências", ""]
    for t in res["tendencias"]:
        linhas += [f"**{PLATAFORMA.get(t['plataforma'])}**" + (f": visualizações {indice(1 + t['variacao_views'])} nas 2 últimas semanas"
                                                               if t["variacao_views"] is not None else ""), "",
                   tabela(["Semana", "Vídeos", "Visualizações (mediana)", "Nota", "Seguidores/mil"],
                          [[s["semana"], s["n"], f(s["views"], 0), f(s["nota"]), f(s["seguidores_por_mil"], 2)] for s in t["semanas"][-8:]]), ""]
    ref = res.get("referencias") or {}
    if ref:
        linhas += [f"**Referências** ({ref['videos']} vídeos públicos de {', '.join(ref['canais'])}, coletados em {ref.get('coletado_em')}). "
                   "O índice compara cada vídeo com a mediana do próprio canal.", ""]
        for dim, titulo in (("formula", "Fórmula do título"), ("duracao", "Duração"), ("tamanho_titulo", "Tamanho do título"),
                            ("papel_no_titulo", "Papel no título"), ("emoji", "Emoji"), ("dia", "Dia de publicação"),
                            ("horario", "Horário de publicação (Brasília)")):
            rows = ref["dimensoes"].get(dim) or []
            if rows:
                linhas += [f"*{titulo}*", "", tabela(["Valor", "Vídeos", "Canais", "Visualizações"],
                           [[r["valor"], r["n"], r["canais"], indice(r["indice"])] for r in rows]), ""]
                if dim in ("dia", "horario"):
                    linhas += ["> Cada referência publica quase sempre no mesmo horário (Mashles27 20h, StreenMann 18h, "
                               "v1tin 12h, YourNoobDude 10h). Esta tabela mostra o costume deles, não prova qual horário é "
                               "melhor: quem decide são os nossos dados.", ""]
        if ref["palavras_dos_melhores"]:
            linhas += ["Palavras que mais aparecem nos títulos que mais renderam: "
                       + ", ".join(f"{w} ({n})" for w, n in ref["palavras_dos_melhores"]), ""]
        if ref["hashtags"]:
            linhas += ["Hashtags mais usadas pelas referências: " + ", ".join(f"{h} ({n})" for h, n in ref["hashtags"]), ""]
        if ref["melhores"]:
            linhas += ["Títulos que mais renderam (acima da mediana do canal):", ""]
            linhas += [f"- {m['titulo']} — {m['canal']}, {indice(m['indice'])}" for m in ref["melhores"][:10]]
            linhas += [""]
    if agenda_md:
        linhas += ["## 9. Agenda de envios", "", agenda_md, ""]
    if res["avisos"]:
        linhas += ["## Avisos dos dados", ""] + [f"- {a}" for a in res["avisos"]] + [""]
    return "\n".join(linhas)


def para_o_claude(res: dict, metas: dict, plano: dict, relatorio: str) -> str:
    return f"""# Pacote para o Claude: títulos, hashtags, ganchos e ideias

Leia este pacote e o relatório abaixo. Depois, para cada episódio da agenda (seção 9) e para 5 episódios novos, escreva:

1. **3 títulos**, cada um com uma fórmula diferente, começando pela que mais rende (seção 5 e referências). No máximo 8
   palavras. O título usa o papel ("Mom", "Grandpa", "Lil bro"), em inglês, que é o idioma do canal.
2. **Descrição** de 1 linha, com uma pergunta que puxe comentário, e o nome do personagem para a série.
3. **Hashtags:** as que estão acima da média (seção 6) + as do assunto, no máximo {plano.get('max_hashtags')} por plataforma.
   Sempre {', '.join(plano.get('hashtags_base', []))}.
4. **Pergunta para o comentário fixado** (o canal é de público geral, com comentários ligados).
5. **Gancho:** o que acontece no 1º segundo. Use o tipo de gancho que mais segura (seção 5) e diga se o roteiro já faz isso.
6. **O próximo teste** que vale a pena (um só por vez por plataforma).
7. **5 ideias de episódio** seguindo as tendências das referências (seção 8): situação que o público de 13+ já viveu
   (escola, trabalho, jogo, internet, família), molde, elenco e o título.

Regras:
- **Não invente números.** Use só o que está aqui. Se um grupo tem menos de {A.MIN_GRUPO} vídeos, trate como palpite.
- O público é **geral: adolescentes e adultos**, o público atual do Roblox. Nada com cara de conteúdo para criança pequena.
- Nada de nome, personagem, música ou bordão de outro canal ou marca. Nada de "brainrot".
- O título promete o que o vídeo mostra: nada de isca enganosa.
- Regras das plataformas: no máximo 3 clarões por segundo, nada perigoso de imitar, ninguém humilhado pela aparência.

Metas atuais: {', '.join(f"{A.NOMES.get(k, k)} ≥ {x}" for k, x in metas.items())}.

---

{relatorio}
"""


def videos_csv(res: dict, caminho: str) -> None:
    campos = ["plataforma", "video_id", "_titulo", "nota", "visualizacoes", "ficou_pct", "ctr_pct", "retencao_pct",
              "conclusao_pct", "seguidores", "seguidores_por_mil", "visitas_perfil", "compartilhamentos_por_mil",
              "comentarios_por_mil", "duracao_s"]
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(campos + ["formula", "gancho", "horario", "dia", "hashtags", "episodio"])
        for v in sorted(res["videos"], key=lambda x: -(x.get("nota") or 0)):
            c = v["_carac"]
            w.writerow([("" if v.get(k) is None else (f"{v[k]:.2f}".replace(".", ",") if isinstance(v.get(k), float) else v[k]))
                        for k in campos] + [c["formula"], c.get("gancho") or "", c.get("horario") or "", c.get("dia") or "",
                                            " ".join(c["hashtags"]), (v.get("_pub") or {}).get("episodio", "")])


def gravar(res: dict, metas: dict, plano: dict, pasta: str, agenda_md: str | None = None) -> dict:
    os.makedirs(pasta, exist_ok=True)
    rel = relatorio_md(res, metas, agenda_md)
    caminhos = {"relatorio": os.path.join(pasta, "relatorio.md"), "claude": os.path.join(pasta, "para_o_claude.md"),
                "csv": os.path.join(pasta, "videos.csv")}
    with open(caminhos["relatorio"], "w", encoding="utf8") as fh:
        fh.write(rel)
    with open(caminhos["claude"], "w", encoding="utf8") as fh:
        fh.write(para_o_claude(res, metas, plano, rel))
    videos_csv(res, caminhos["csv"])
    return caminhos
