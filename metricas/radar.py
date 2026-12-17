"""Observações públicas ficam separadas dos resultados do canal."""
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import analise
import editorial

REDES = {"youtube": ("youtube.com", "youtu.be"), "instagram": ("instagram.com",), "tiktok": ("tiktok.com",)}
CRITERIOS = ("potencial", "relevancia", "originalidade", "urgencia", "custo")


def historico(arquivo, agora, avisos):
    grupos = defaultdict(dict)
    if arquivo.exists():
        for n, linha in enumerate(arquivo.read_text(encoding="utf8").splitlines(), 1):
            try:
                x = json.loads(linha)
                rede, url, views = x["rede"], x["url"], x["views"]
                host = urlparse(url).hostname or ""
                t = datetime.fromisoformat(x["em"])
                if not url.startswith("https://") or not any(host == d or host.endswith("." + d) for d in REDES[rede]):
                    raise ValueError
                if type(views) is not int or views < 0 or t > agora:
                    raise ValueError
                if (agora - t).days < 14:
                    grupos[rede, url][t] = views
            except (ValueError, KeyError, TypeError, AttributeError):
                avisos.append(f"radar: observação inválida na linha {n}")
    return grupos


def sinal(amostras, agora):
    pontos = sorted(amostras.items())
    if not pontos or (agora - pontos[-1][0]).days >= 3:
        return {}
    t, views = pontos[-1]
    info = {"views": views, "em": t.isoformat()}
    taxas = []
    for anterior, v in reversed(pontos[:-1]):
        horas = (t - anterior).total_seconds() / 3600
        if horas < 1:
            continue
        if horas > 72 or views < v:
            break
        taxas.append((views - v) / horas)
        t, views = anterior, v
        if len(taxas) == 2:
            break
    if taxas:
        info["views_h"] = round(taxas[0], 2)
    if len(taxas) == 2:
        info["acelerando"] = taxas[0] > taxas[1]
    return info


def classificar(ideias, grupos, res, agora):
    sinais = {k: sinal(v, agora) for k, v in grupos.items()}
    datados = [v for v in res["videos"] if v.get("_quando") and v.get("exportado_em") and not v["_jovem"]]
    notas = {(g["plataforma"], g["valor"]): g for g in analise.comparar(datados, "gancho")}
    fila = []
    for item in ideias:
        if editorial.reservada(item) or item.get("concluido"):
            continue
        rede = item["rede"]
        dados = sinais.get((rede, item["url"]), {})
        taxa = dados.get("views_h", 0)
        pares = [s["views_h"] for (r, _), s in sinais.items() if r == rede and "views_h" in s]
        impulso = 0
        if taxa > 0:
            impulso = 5 + 10 * sum(v < taxa for v in pares) / len(pares)
            if dados.get("acelerando"):
                impulso += 5
        grupo = notas.get((rede, item["gancho"]), {})
        indice = grupo.get("nota_indice")
        ajuste = 0 if indice is None else max(-10, min(10, (indice - 1) * 20))
        base = sum(item[k] * peso for k, peso in zip(CRITERIOS, (4, 3, 4, 3, -2)))
        fila.append({**item, "sinal": dados, "grupo": grupo, "prioridade": round(base + impulso + ajuste, 2)})
    return sorted(fila, key=lambda i: -i["prioridade"])


def gerar(raiz, res, pasta):
    base = Path(raiz) / "metricas"
    agora = datetime.now(timezone.utc)
    grupos = historico(base / "observacoes.jsonl", agora, res["avisos"])
    ideias = {}
    for arq in (base / "ideias.json", base / "ideias_locais.json"):
        if arq.exists():
            try:
                itens = json.loads(arq.read_text(encoding="utf8"))
                for item in itens:
                    if item.get("rede") not in REDES or not all(isinstance(item.get(k), str)
                            for k in ("titulo", "url", "roteiro", "direcao", "gancho")):
                        raise ValueError("campos obrigatórios ausentes")
                    if not all(type(item.get(k)) is int and 1 <= item[k] <= 5 for k in CRITERIOS):
                        raise ValueError("notas fora de 1 a 5")
                    ideias[item["titulo"]] = item
            except (ValueError, AttributeError, TypeError) as erro:
                res["avisos"].append(f"{arq.name}: {erro}")
    fila = classificar(ideias.values(), grupos, res, agora)
    estilo = base.parent / "montagem" / "estilo.json"
    if not estilo.exists():
        estilo = Path(__file__).resolve().parents[1] / "montagem" / "estilo.json"
    visual = json.loads(estilo.read_bytes())["identidade"]
    linhas = ["# Pauta de produção", f"Identidade obrigatória {visual['id']} · {visual['guia']} · {visual['referencia']}",
              "Preservar a próxima entrega de cada série ativa: " + ", ".join(editorial.ATIVAS),
              "Vaga experimental independente. Prioridade editorial, sem previsão de audiência."]
    for i in fila[:3]:
        linhas.extend([f"## {i['titulo']} ({i['prioridade']})", i["roteiro"], i["direcao"],
                       f"{i['rede']} · {i['url']} · {i['sinal'] or 'sem coleta recente'}",
                       f"Gancho: {i['gancho']} · índice relativo: {i['grupo'].get('nota_indice', 'sem amostra')}"])
        if i["grupo"]:
            g = i["grupo"]
            linhas.append(f"Amostra de {g['n']} vídeos. Medianas de retenção (%), compartilhamentos e seguidores por mil: "
                          f"{g['retencao_pct']}, {g['compartilhamentos_por_mil']}, {g['seguidores_por_mil']}")
    for rede in REDES:
        top = sorted(((s["views"], url) for (r, url), a in grupos.items()
                      if r == rede and (s := sinal(a, agora))), reverse=True)
        linhas.append(f"{rede} · maiores da amostra recente: {top[:3] or 'sem coleta'}")
    arquivo = Path(pasta) / "pauta.md"
    arquivo.write_text("\n\n".join(linhas) + "\n", encoding="utf8")
    (Path(pasta) / "fila.json").write_text(json.dumps(fila, ensure_ascii=False, indent=2), encoding="utf8")
    return str(arquivo)
