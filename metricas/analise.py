"""Análise das métricas: leads, CTR, gancho, retenção, fórmulas de título, hashtags, horários, testes, tendências e
referências.

Regra de ouro: **poucos vídeos não dão conclusão.** Um grupo só entra nas comparações com pelo menos MIN_GRUPO vídeos,
e a lista avisa quando ainda é tendência. Vídeos com menos de 48 h ficam fora (os números ainda estão subindo).
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import os
import re
import statistics
from collections import Counter, defaultdict

import dados as D

MIN_GRUPO = 3
MIN_TESTE = 5           # vídeos por braço de um teste antes de declarar vencedor
DIFERENCA_TESTE = 0.15  # o vencedor precisa ficar 15 % acima
IDADE_MINIMA_H = 48

PAPEIS = ("mom", "dad", "grandpa", "grandma", "granny", "sis", "bro", "brother", "sister", "sibling", "cousin", "teacher",
          "friend", "dog", "cat", "me", "you", "kid", "parents", "family", "mãe", "pai", "vô", "vó", "avô", "avó", "irmão",
          "irmã", "primo", "prima", "professor", "amigo")
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")

# pesos da nota do vídeo (cada métrica vira posição de 0 a 1 dentro da plataforma; faltando, os pesos se redistribuem)
PESOS = {"ficou_pct": 0.25, "ctr_pct": 0.10, "retencao_pct": 0.20, "conclusao_pct": 0.10, "seguidores_por_mil": 0.20,
         "compartilhamentos_por_mil": 0.10, "visualizacoes": 0.05}

NOMES = {"ficou_pct": "ficaram para assistir (%)", "ctr_pct": "CTR (%)", "retencao_pct": "retenção média (%)",
         "conclusao_pct": "assistiram até o fim (%)", "seguidores_por_mil": "novos seguidores por mil visualizações",
         "visitas_por_mil": "visitas ao perfil por mil", "compartilhamentos_por_mil": "compartilhamentos por mil",
         "comentarios_por_mil": "comentários por mil", "visualizacoes": "visualizações", "nota": "nota geral (0 a 100)"}


# =====================================================================================================================
# Características de um título e de um vídeo
# =====================================================================================================================
def formula_do_titulo(titulo: str) -> str:
    t = (titulo or "").strip().lower()
    if not t:
        return "sem título"
    if t.startswith("pov"):
        return "POV"
    if "be like" in t:
        return "… be like"
    if re.search(r"\b(vs|versus|x)\b", t) and re.search(r"\b(now|then|before|after|antes|agora|20\d\d)\b", t):
        return "antes × agora"
    if t.startswith(("when ", "quando ")):
        return "When …"
    if re.match(r"^(that|your|the|o|a|aquele|aquela|seu|sua)\b.*\b(who|que)\b", t):
        return "tipo de pessoa"
    if "part" in t or "parte" in t or re.search(r"\(\d+\)|#\d+\b", t):
        return "série / parte"
    if t.endswith("?"):
        return "pergunta"
    if len(t.split()) <= 3:
        return "curto (até 3 palavras)"
    return "outro"


def hashtags_de(*textos: str) -> list[str]:
    vistos = []
    for texto in textos:
        for h in re.findall(r"#[\wÀ-ÿ]+", texto or ""):
            h = h.lower()
            if h not in vistos:
                vistos.append(h)
    return vistos


def sem_hashtags(texto: str) -> str:
    return re.sub(r"\s*#[\wÀ-ÿ]+", "", texto or "").strip()


def faixa(valor, limites, rotulos):
    if valor is None:
        return None
    for lim, rot in zip(limites, rotulos):
        if valor <= lim:
            return rot
    return rotulos[-1]


def faixa_hora(h: int | None) -> str | None:
    if h is None:
        return None
    for ini, fim, rot in ((5, 9, "05h–09h"), (9, 12, "09h–12h"), (12, 14, "12h–14h"), (14, 17, "14h–17h"),
                          (17, 19, "17h–19h"), (19, 21, "19h–21h"), (21, 24, "21h–00h")):
        if ini <= h < fim:
            return rot
    return "00h–05h"


DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


def caracteristicas(titulo: str, texto: str = "", hashtags=None, duracao=None, quando: dt.datetime | None = None) -> dict:
    titulo_limpo = sem_hashtags(titulo)
    tags = list(hashtags or []) or hashtags_de(titulo, texto)
    palavras = len(titulo_limpo.split())
    baixo = titulo_limpo.lower()
    tem_hora = quando is not None and (quando.hour or quando.minute)
    return {
        "formula": formula_do_titulo(titulo_limpo),
        "papel_no_titulo": "com papel" if any(re.search(r"\b" + re.escape(p) + r"\b", baixo) for p in PAPEIS) else "sem papel",
        "emoji": "com emoji" if EMOJI.search(titulo or "") else "sem emoji",
        "tamanho_titulo": faixa(palavras, (4, 7, 10), ("até 4 palavras", "5–7 palavras", "8–10 palavras", "11+ palavras")),
        "qtd_hashtags": faixa(len(tags), (0, 2, 4), ("nenhuma", "1–2", "3–4", "5+")),
        "duracao": faixa(duracao, (15, 25, 40, 60), ("até 15 s", "16–25 s", "26–40 s", "41–60 s", "mais de 60 s")),
        "dia": DIAS[quando.weekday()] if quando else None,
        "horario": faixa_hora(quando.hour) if tem_hora else None,
        "hashtags": tags,
    }


# =====================================================================================================================
# Episódios e registro de publicações (o que nós sabemos de cada vídeo)
# =====================================================================================================================
def gancho_do_episodio(ep: dict) -> str:
    """Tipo de gancho pelos eventos dos primeiros 1,5 s (pode ser fixado em publicacao.gancho)."""
    pub = ep.get("publicacao") or {}
    if pub.get("gancho"):
        return pub["gancho"]
    t0, tipos = 0.0, []
    for plano in ep.get("planos", []):
        for ev in plano.get("eventos", []):
            if t0 + float(ev.get("t", 0)) <= 1.5:
                tipos.append(ev)
        t0 += float(plano.get("dur", 0))
        if t0 > 1.5:
            break
    if any(ev.get("tipo") == "tela" or (ev.get("tipo") == "som" and str(ev.get("som", "")).startswith("impacto/")) for ev in tipos):
        return "impacto logo de cara"
    if any(ev.get("tipo") == "rosto" and ("CHOQUE" in json.dumps(ev) or "BRAVO" in json.dumps(ev)) for ev in tipos):
        return "reação no rosto"
    if any(ev.get("tipo") == "fala" and str(ev.get("texto", "")).strip().endswith("?") for ev in tipos):
        return "pergunta"
    if any(ev.get("tipo") == "fala" for ev in tipos):
        return "fala logo de cara"
    return "situação calma"


def carregar_episodios(pasta: str) -> dict[str, dict]:
    eps = {}
    for p in glob.glob(os.path.join(pasta, "*.json")):
        with open(p, encoding="utf8") as f:
            ep = json.load(f)
        if ep.get("teste"):
            continue
        quem = set((ep.get("elenco") or {}).keys())
        for plano in ep.get("planos", []):
            for ev in plano.get("eventos", []):
                if ev.get("quem"):
                    quem.add(ev["quem"])
        ep["_personagens"] = sorted(quem)
        ep["_gancho"] = gancho_do_episodio(ep)
        ep["_duracao"] = sum(float(pl.get("dur", 0)) for pl in ep.get("planos", []))
        eps[ep.get("episodio") or os.path.splitext(os.path.basename(p))[0]] = ep
    return eps


def carregar_publicados(caminho: str) -> list[dict]:
    if not os.path.exists(caminho):
        return []
    with open(caminho, encoding="utf8") as f:
        return json.load(f).get("publicados", [])


def _chave_titulo(t: str) -> str:
    return D.normalizar(sem_hashtags(t or ""))


def ligar(videos: list[dict], publicados: list[dict], episodios: dict[str, dict]) -> None:
    """Liga cada linha exportada ao registro de publicação (pelo id, pelo link ou pelo título) e ao episódio."""
    por_id = {(p["plataforma"], str(p.get("video_id"))): p for p in publicados if p.get("video_id")}
    por_titulo = {(p["plataforma"], _chave_titulo(p.get("titulo", ""))): p for p in publicados if p.get("titulo")}
    for v in videos:
        pub = por_id.get((v["plataforma"], str(v.get("video_id"))))
        if not pub and v.get("link"):
            pub = next((p for p in publicados if p.get("video_id") and str(p["video_id"]) in v["link"]), None)
        if not pub:
            pub = por_titulo.get((v["plataforma"], _chave_titulo(v.get("titulo") or v.get("texto_post", ""))))
        v["_pub"] = pub or {}
        ep = episodios.get((pub or {}).get("episodio", ""))
        v["_ep"] = ep or {}


# =====================================================================================================================
# Métricas derivadas e nota
# =====================================================================================================================
def _por_mil(a, b):
    return a / b * 1000 if a is not None and b else None


def derivar(v: dict) -> None:
    views = v.get("visualizacoes")
    v["seguidores_por_mil"] = _por_mil(v.get("seguidores"), views)
    v["visitas_por_mil"] = _por_mil(v.get("visitas_perfil"), views)
    v["compartilhamentos_por_mil"] = _por_mil(v.get("compartilhamentos"), views)
    v["comentarios_por_mil"] = _por_mil(v.get("comentarios"), views)
    dur = v.get("duracao_s") or (v.get("_ep") or {}).get("_duracao")
    if v.get("retencao_pct") is None and v.get("tempo_medio_s") and dur:
        v["retencao_pct"] = min(300.0, v["tempo_medio_s"] / dur * 100)
    pub = v.get("_pub") or {}
    quando = None
    if pub.get("horario"):
        quando = D.data(pub["horario"])
    quando = quando or v.get("data")
    v["_quando"] = quando
    texto = v.get("texto_post") or pub.get("descricao", "")
    titulo = pub.get("titulo") or v.get("titulo") or sem_hashtags(texto)[:100]
    v["_titulo"] = titulo
    v["_carac"] = caracteristicas(titulo, texto, pub.get("hashtags"), dur, quando)
    ep = v.get("_ep") or {}
    v["_carac"]["molde"] = (ep.get("publicacao") or {}).get("molde") or pub.get("molde")
    v["_carac"]["gancho"] = ep.get("_gancho") or pub.get("gancho")
    v["_carac"]["personagens"] = ep.get("_personagens") or []
    v["_teste"] = pub.get("teste") or {}
    idade = None
    if quando and v.get("exportado_em"):
        idade = (v["exportado_em"] - quando).total_seconds() / 3600
    v["_jovem"] = idade is not None and idade < IDADE_MINIMA_H


def f_ind(x) -> str:
    """Índice 1,23 -> '+23 %'."""
    if x is None:
        return "—"
    d = (x - 1) * 100
    return ("+" if d >= 0 else "") + f"{d:.0f} %"


def mediana(valores):
    vals = [x for x in valores if x is not None]
    return statistics.median(vals) if vals else None


def posicao(valor, todos):
    vals = sorted(x for x in todos if x is not None)
    if valor is None or not vals:
        return None
    if len(vals) == 1:
        return 0.5
    abaixo = sum(1 for x in vals if x < valor)
    iguais = sum(1 for x in vals if x == valor)
    return (abaixo + (iguais - 1) / 2) / (len(vals) - 1)


def dar_notas(videos: list[dict]) -> None:
    por_plat = defaultdict(list)
    for v in videos:
        por_plat[v["plataforma"]].append(v)
    for lista in por_plat.values():
        colunas = {m: [x.get(m) for x in lista] for m in PESOS}
        for v in lista:
            soma = peso = 0.0
            for m, w in PESOS.items():
                p = posicao(v.get(m), colunas[m])
                if p is not None:
                    soma += p * w
                    peso += w
            v["nota"] = round(soma / peso * 100, 1) if peso else None


# =====================================================================================================================
# Comparações
# =====================================================================================================================
DIMENSOES = ("formula", "papel_no_titulo", "emoji", "tamanho_titulo", "qtd_hashtags", "duracao", "dia", "horario",
             "molde", "gancho")
METRICAS_GRUPO = ("nota", "ficou_pct", "ctr_pct", "retencao_pct", "seguidores_por_mil", "visualizacoes",
                  "compartilhamentos_por_mil")


def comparar(videos: list[dict], dimensao: str, minimo: int = MIN_GRUPO) -> list[dict]:
    """Para cada valor da dimensão: n e a mediana de cada métrica dividida pela mediana da plataforma."""
    saida = []
    por_plat = defaultdict(list)
    for v in videos:
        por_plat[v["plataforma"]].append(v)
    for plat, lista in por_plat.items():
        base = {m: mediana(x.get(m) for x in lista) for m in METRICAS_GRUPO}
        grupos = defaultdict(list)
        for v in lista:
            valores = v["_carac"].get(dimensao)
            for val in (valores if isinstance(valores, list) else [valores]):
                if val:
                    grupos[val].append(v)
        for val, g in grupos.items():
            if len(g) < minimo:
                continue
            linha = {"plataforma": plat, "dimensao": dimensao, "valor": val, "n": len(g)}
            for m in METRICAS_GRUPO:
                med = mediana(x.get(m) for x in g)
                linha[m] = med
                linha[m + "_indice"] = (med / base[m]) if med is not None and base[m] else None
            saida.append(linha)
    saida.sort(key=lambda r: (r["plataforma"], -(r.get("nota_indice") or 0)))
    return saida


def hashtags_rank(videos: list[dict], minimo: int = MIN_GRUPO) -> list[dict]:
    saida = []
    for plat in sorted({v["plataforma"] for v in videos}):
        lista = [v for v in videos if v["plataforma"] == plat]
        base = mediana(v.get("nota") for v in lista)
        base_views = mediana(v.get("visualizacoes") for v in lista)
        cont = defaultdict(list)
        for v in lista:
            for h in v["_carac"]["hashtags"]:
                cont[h].append(v)
        for h, g in cont.items():
            if len(g) < minimo:
                continue
            nota = mediana(x.get("nota") for x in g)
            views = mediana(x.get("visualizacoes") for x in g)
            saida.append({"plataforma": plat, "hashtag": h, "n": len(g), "nota": nota,
                          "nota_indice": nota / base if nota is not None and base else None,
                          "views_indice": views / base_views if views is not None and base_views else None})
    saida.sort(key=lambda r: (r["plataforma"], -(r.get("nota_indice") or 0)))
    return saida


def resultados_testes(videos: list[dict]) -> list[dict]:
    """Testes A/B registrados na publicação: {'nome': 'formula_titulo', 'braco': 'POV'}."""
    testes = defaultdict(lambda: defaultdict(list))
    for v in videos:
        t = v.get("_teste") or {}
        if t.get("nome") and t.get("braco"):
            testes[(v["plataforma"], t["nome"])][t["braco"]].append(v)
    saida = []
    for (plat, nome), bracos in testes.items():
        linhas = []
        for braco, g in bracos.items():
            linhas.append({"braco": braco, "n": len(g), "nota": mediana(x.get("nota") for x in g),
                           "ficou_pct": mediana(x.get("ficou_pct") for x in g),
                           "seguidores_por_mil": mediana(x.get("seguidores_por_mil") for x in g)})
        linhas.sort(key=lambda r: -(r["nota"] or 0))
        vencedor, situacao = None, "coletando"
        if len(linhas) >= 2 and all(r["n"] >= MIN_TESTE for r in linhas):
            a, b = linhas[0], linhas[1]
            if a["nota"] and b["nota"] and a["nota"] >= b["nota"] * (1 + DIFERENCA_TESTE):
                vencedor, situacao = a["braco"], "vencedor"
            else:
                situacao = "empate (diferença menor que 15 %)"
        saida.append({"plataforma": plat, "teste": nome, "bracos": linhas, "situacao": situacao, "vencedor": vencedor})
    return saida


def tendencias(videos: list[dict]) -> list[dict]:
    """Semana a semana: mediana de visualizações e da nota; compara as 2 últimas semanas com as 2 anteriores."""
    saida = []
    for plat in sorted({v["plataforma"] for v in videos}):
        lista = [v for v in videos if v["plataforma"] == plat and v.get("_quando")]
        if not lista:
            continue
        semanas = defaultdict(list)
        for v in lista:
            ano, sem, _ = v["_quando"].isocalendar()
            semanas[f"{ano}-S{sem:02d}"].append(v)
        ordem = sorted(semanas)
        linhas = [{"semana": s, "n": len(semanas[s]), "views": mediana(x.get("visualizacoes") for x in semanas[s]),
                   "nota": mediana(x.get("nota") for x in semanas[s]),
                   "seguidores_por_mil": mediana(x.get("seguidores_por_mil") for x in semanas[s])} for s in ordem]
        direcao = None
        if len(linhas) >= 4:
            rec = mediana(x["views"] for x in linhas[-2:])
            ant = mediana(x["views"] for x in linhas[-4:-2])
            if rec and ant:
                direcao = (rec - ant) / ant
        saida.append({"plataforma": plat, "semanas": linhas, "variacao_views": direcao})
    return saida


# =====================================================================================================================
# Referências
# =====================================================================================================================
def _num_ref(x):
    return D.numero(x, inteiro=True) if not isinstance(x, (int, float)) else float(x)


def analisar_referencias(caminho: str) -> dict:
    """Lê metricas/referencias.json (dados públicos dos canais de referência) e compara fórmulas, tamanhos e hashtags.

    As visualizações são divididas pela mediana do próprio canal, para um canal grande não engolir os outros.
    """
    if not os.path.exists(caminho):
        return {}
    with open(caminho, encoding="utf8") as f:
        bruto = json.load(f)
    linhas = []
    for canal in bruto.get("canais", []):
        vids, vistos = [], set()
        for v in canal.get("videos", []):
            chave = v.get("url") or v.get("titulo")
            if v.get("titulo") and chave not in vistos:
                vistos.add(chave)
                vids.append(v)
        base = mediana(_num_ref(v.get("visualizacoes")) for v in vids)
        for v in vids:
            views = _num_ref(v.get("visualizacoes"))
            quando = D.data(v.get("publicado_brt") or v.get("publicado")) if (v.get("publicado_brt") or v.get("publicado")) else None
            c = caracteristicas(v["titulo"], "", [h.lower() for h in v.get("hashtags") or []], v.get("duracao_s"), quando)
            linhas.append({"canal": canal.get("canal"), "titulo": v["titulo"], "views": views,
                           "indice": views / base if views and base else None, "carac": c, "lista": v.get("lista")})
    dims = {}
    for dim in ("formula", "papel_no_titulo", "emoji", "tamanho_titulo", "duracao", "dia", "horario"):
        grupos = defaultdict(list)
        for l in linhas:
            if l["carac"].get(dim):
                grupos[l["carac"][dim]].append(l)
        dims[dim] = sorted(({"valor": k, "n": len(g), "canais": len({x["canal"] for x in g}),
                             "indice": mediana(x["indice"] for x in g)} for k, g in grupos.items() if len(g) >= MIN_GRUPO),
                           key=lambda r: -(r["indice"] or 0))
    tags = Counter(h for l in linhas for h in l["carac"]["hashtags"])
    topo = sorted((l for l in linhas if l["indice"]), key=lambda l: -l["indice"])[:15]
    palavras = Counter()
    for l in topo:
        for w in re.findall(r"[a-zà-ÿ']{4,}", sem_hashtags(l["titulo"]).lower()):
            if w not in ("when", "your", "that", "with", "this", "have", "they", "from", "what", "like", "quando", "para",
                         "roblox", "animação", "animacao", "animation", "nesse", "it's", "the"):
                palavras[w] += 1
    return {"coletado_em": bruto.get("coletado_em"), "videos": len(linhas),
            "canais": sorted({l["canal"] for l in linhas}), "dimensoes": dims,
            "hashtags": tags.most_common(15), "melhores": topo, "palavras_dos_melhores": palavras.most_common(15),
            "horarios": bruto.get("horarios", []), "outros": bruto.get("outros", [])}


# =====================================================================================================================
# Tudo junto
# =====================================================================================================================
def analisar(raiz: str) -> dict:
    pasta = os.path.join(raiz, "metricas")
    videos, avisos = D.ler_entrada(os.path.join(pasta, "entrada"))
    episodios = carregar_episodios(os.path.join(raiz, "episodios"))
    publicados = carregar_publicados(os.path.join(pasta, "publicados.json"))
    ligar(videos, publicados, episodios)
    for v in videos:
        derivar(v)
    jovens = [v for v in videos if v["_jovem"]]
    maduros = [v for v in videos if not v["_jovem"]]
    dar_notas(maduros)
    return {
        "gerado_em": dt.datetime.now().strftime("%d/%m/%Y %H:%M"),
        "videos": maduros, "jovens": jovens, "avisos": avisos,
        "comparacoes": {d: comparar(maduros, d) for d in DIMENSOES},
        "personagens": comparar(maduros, "personagens"),
        "hashtags": hashtags_rank(maduros),
        "testes": resultados_testes(maduros),
        "tendencias": tendencias(maduros),
        "referencias": analisar_referencias(os.path.join(pasta, "referencias.json")),
        "publicados": publicados,
    }
