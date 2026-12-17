"""Agenda de envios: qual episódio, em que plataforma, em que horário, com que título, hashtags e teste.

- Demanda configurável em metricas/plano.json (ex.: 2 vídeos por dia, 7 dias).
- Horários: os melhores pelos nossos dados (com 3+ vídeos na faixa); enquanto faltam dados, os horários iniciais do plano.
  Uma parte dos envios (proporcao_exploracao) vai de propósito para um horário ainda não testado.
- Títulos: entre os candidatos do episódio (publicacao.titulos), vence a fórmula que mais rende nos nossos dados; sem
  dados, a que mais rende nas referências. Se houver teste ativo, os braços se alternam entre os episódios.
- Hashtags: as fixas do plano + as do episódio + as que ficaram acima da média, até o máximo de cada plataforma.
- Cada envio vira uma pasta envios/<data>_<hora>_<plataforma>_<EP>/ com publicar.json, publicar.txt e o vídeo.
  Quem publica é o Claude no navegador do computador de gravação, com o "pode publicar" do dono para cada lote, usando o
  agendamento da própria plataforma. Depois, `produzir.py publicado <pasta> --id <id>` registra o envio.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil

import analise as A
import editorial

FAIXA_PARA_HORA = {"05h–09h": "07:30", "09h–12h": "10:30", "12h–14h": "12:30", "14h–17h": "15:30", "17h–19h": "18:00",
                   "19h–21h": "20:00", "21h–00h": "21:30", "00h–05h": "00:30"}


def _minutos(h: str) -> int:
    hh, mm = h.split(":")
    return int(hh) * 60 + int(mm)


def horarios_do_dia(plat: str, plano: dict, res: dict, quantos: int, explorar: bool) -> list[tuple[str, str]]:
    """-> [(HH:MM, motivo)]."""
    dados = [r for r in res["comparacoes"].get("horario", []) if r["plataforma"] == plat and r.get("nota_indice")]
    dados.sort(key=lambda r: -r["nota_indice"])
    escolhidos = [(FAIXA_PARA_HORA[r["valor"]], f"melhor faixa nos nossos dados ({A.f_ind(r['nota_indice'])}, {r['n']} vídeos)")
                  for r in dados if r["nota_indice"] >= 1.0]
    iniciais = plano.get("horarios_iniciais", {}).get(plat, ["12:30", "18:30", "20:30"])
    for h in iniciais:
        if len(escolhidos) >= quantos + 1:
            break
        escolhidos.append((h, "horário inicial do plano (ainda sem dados)"))
    testadas = {r["valor"] for r in res["comparacoes"].get("horario", []) if r["plataforma"] == plat}
    if explorar:
        novos = [h for h in FAIXA_PARA_HORA.values() if A.faixa_hora(int(h[:2])) not in testadas
                 and h not in [e[0] for e in escolhidos] and 7 <= int(h[:2]) <= 22]
        if novos:
            escolhidos.insert(min(quantos - 1, len(escolhidos)), (novos[0], "teste de horário (faixa ainda sem dados)"))
    final, minimo = [], int(plano.get("intervalo_minimo_h", 4) * 60)
    for h, motivo in escolhidos:
        if all(abs(_minutos(h) - _minutos(o)) >= minimo for o, _ in final):
            final.append((h, motivo))
        if len(final) == quantos:
            break
    for h in ("12:30", "18:30", "21:00", "09:30", "15:30"):
        if len(final) == quantos:
            break
        if all(abs(_minutos(h) - _minutos(o)) >= minimo for o, _ in final):
            final.append((h, "preenchimento"))
    return sorted(final)


def ranking_formulas(plat: str, res: dict) -> list[tuple[str, float, str]]:
    """Nossos dados desta plataforma; depois os nossos das outras; por fim, as referências."""
    linhas = sorted((r for r in res["comparacoes"].get("formula", []) if r.get("nota_indice")), key=lambda r: -r["nota_indice"])
    desta = [(r["valor"], r["nota_indice"], f"nossos dados, {r['n']} vídeos") for r in linhas if r["plataforma"] == plat]
    outras = [(r["valor"], r["nota_indice"], f"nossos dados no {r['plataforma']}, {r['n']} vídeos")
              for r in linhas if r["plataforma"] != plat]
    refs = sorted(((r["valor"], r["indice"], f"referências, {r['n']} vídeos")
                   for r in ((res.get("referencias") or {}).get("dimensoes") or {}).get("formula", []) if r.get("indice")),
                  key=lambda x: -x[1])
    vistos, saida = set(), []
    for v, i, m in desta + outras + refs:
        if v not in vistos:
            vistos.add(v)
            saida.append((v, i, m))
    return saida


def escolher_titulo(ep: dict, plat: str, res: dict, plano: dict, contador_teste: dict) -> tuple[str, str, dict]:
    pub = ep.get("publicacao") or {}
    candidatos = [t for t in pub.get("titulos") or [] if t] or [(ep.get("titulo") or {}).get("texto", ep.get("episodio", ""))]
    por_formula = {}
    for t in candidatos:
        por_formula.setdefault(A.formula_do_titulo(t), t)
    encerrados = {(t["plataforma"], t["teste"]): t["vencedor"] for t in res.get("testes", []) if t.get("vencedor")}
    for teste in plano.get("testes", []):
        if teste.get("nome") != "formula_titulo" or teste.get("plataforma", plat) != plat:
            continue
        vencedor = encerrados.get((plat, teste["nome"]))
        if vencedor:
            if vencedor in por_formula:
                return por_formula[vencedor], f"teste encerrado: vence **{vencedor}** (troque o teste no plano)", {}
            continue
        bracos = [b for b in teste.get("bracos", []) if b in por_formula]
        if len(bracos) >= 2:
            k = contador_teste.get((plat, teste["nome"]), 0)
            contador_teste[(plat, teste["nome"])] = k + 1
            braco = bracos[k % len(bracos)]
            return por_formula[braco], f"teste de título: braço **{braco}**", {"nome": "formula_titulo", "braco": braco}
    for formula, ind, motivo in ranking_formulas(plat, res):
        if formula in por_formula:
            return por_formula[formula], f"fórmula **{formula}** ({A.f_ind(ind)}, {motivo})", {}
    return candidatos[0], "primeiro título do roteiro (sem dados para escolher)", {}


def escolher_hashtags(ep: dict, plat: str, res: dict, plano: dict) -> list[str]:
    maximo = (plano.get("max_hashtags") or {}).get(plat, 4)
    tags = [h.lower() for h in plano.get("hashtags_base", [])]
    tags += [h.lower() for h in ((ep.get("publicacao") or {}).get("hashtags") or [])]
    tags += [h["hashtag"] for h in res["hashtags"] if h["plataforma"] == plat and (h.get("nota_indice") or 0) >= 1.15]
    ruins = {h["hashtag"] for h in res["hashtags"] if h["plataforma"] == plat and h.get("nota_indice") and h["nota_indice"] <= 0.85}
    saida = []
    for h in tags:
        h = h if h.startswith("#") else "#" + h
        if h not in saida and h not in ruins:
            saida.append(h)
    return saida[:maximo]


def arquivo_do_video(raiz: str, ep_id: str) -> str | None:
    for nome in (f"{ep_id}_final.mp4", f"{ep_id}_curto.mp4"):
        p = os.path.join(raiz, "saida", ep_id, nome)
        if os.path.exists(p):
            return p
    return None


def fila(raiz: str, episodios: dict, publicados: list[dict], plataformas: list[str], exigir_video: bool) -> list[str]:
    feitos = {(p.get("episodio"), p.get("plataforma")) for p in publicados}
    ids = []
    bloqueios = {}
    def nome_serie(ep):
        return ep.get("serie") or (ep.get("publicacao") or {}).get("serie")

    for ep_id, ep in episodios.items():
        if ep.get("teste") or ep.get("formato") == "teste":
            continue
        if all((ep_id, p) in feitos for p in plataformas if p in ep.get("destinos", plataformas)):
            continue
        arquivo = arquivo_do_video(raiz, ep_id) if exigir_video else None
        falta_video = exigir_video and (not arquivo or (
            ep.get("formato", "principal") == "principal" and arquivo.endswith("_curto.mp4")))
        if not ep.get("publicacao") or falta_video or any(editorial.erros(ep, ep["_duracao"])):
            serie = nome_serie(ep)
            if serie and "ordem" in ep:
                bloqueios[serie] = min(bloqueios.get(serie, ep["ordem"]), ep["ordem"])
            continue
        ids.append(ep_id)
    ids.sort(key=lambda e: (episodios[e]["publicacao"].get("prioridade", 50), e))
    series = {}
    avulsos = []
    for codigo in ids:
        ep = episodios[codigo]
        serie = nome_serie(ep)
        if serie in bloqueios and ep.get("ordem", 0) >= bloqueios[serie]:
            continue
        if serie:
            series.setdefault(serie, []).append(codigo)
        else:
            avulsos.append(codigo)
    for lista in series.values():
        lista.sort(key=lambda e: episodios[e].get("ordem", 0))
    # Uma rodada reserva uma entrega de cada série e uma vaga independente.
    filas = [*series.values(), avulsos]
    return [lista[i] for i in range(max(map(len, filas))) for lista in filas if i < len(lista)]


def montar_agenda(raiz: str, plano: dict, res: dict, episodios: dict, inicio: dt.date | None = None,
                  exigir_video: bool = True) -> list[dict]:
    plats = [p for p, c in (plano.get("plataformas") or {}).items() if c.get("ativa", True)]
    publicados = res.get("publicados") or []
    ids = fila(raiz, episodios, publicados, plats, exigir_video)
    por_dia = int(plano.get("videos_por_dia", 1))
    dias = int(plano.get("dias", 7))
    inicio = inicio or (dt.date.today() + dt.timedelta(days=1))
    explorar_a_cada = max(1, round(1 / plano["proporcao_exploracao"])) if plano.get("proporcao_exploracao") else 0
    contador_teste, envios, k = {}, [], 0
    for d in range(dias):
        dia = inicio + dt.timedelta(days=d)
        horas = {p: horarios_do_dia(p, plano, res, por_dia, bool(explorar_a_cada) and (d % explorar_a_cada == explorar_a_cada - 1))
                 for p in plats}
        for s in range(por_dia):
            if k >= len(ids):
                break
            ep_id = ids[k]
            k += 1
            ep = episodios[ep_id]
            pub = ep.get("publicacao") or {}
            for p in plats:
                if p not in ep.get("destinos", plats):
                    continue
                if (ep_id, p) in {(x.get("episodio"), x.get("plataforma")) for x in publicados}:
                    continue
                hora, motivo_hora = horas[p][s] if s < len(horas[p]) else ("18:30", "preenchimento")
                titulo, motivo_titulo, teste = escolher_titulo(ep, p, res, plano, contador_teste)
                tags = escolher_hashtags(ep, p, res, plano)
                criancas = ((plano.get("plataformas") or {}).get(p) or {}).get("feito_para_criancas")
                descricao = (pub.get("descricao") or "").strip()
                envios.append({
                    "episodio": ep_id, "plataforma": p, "data": dia.isoformat(), "hora": hora,
                    "horario": f"{dia.isoformat()} {hora}", "titulo": titulo, "descricao": descricao, "hashtags": tags,
                    "pergunta_fixada": None if criancas else pub.get("pergunta"),
                    "feito_para_criancas": criancas, "gancho": ep.get("_gancho"), "molde": pub.get("molde"),
                    "teste": teste, "motivos": {"horario": motivo_hora, "titulo": motivo_titulo},
                    "video": arquivo_do_video(raiz, ep_id),
                })
    return envios


def texto_para_colar(e: dict) -> str:
    tags = " ".join(e["hashtags"])
    if e["plataforma"] == "youtube":
        corpo = f"TÍTULO:\n{e['titulo']} {tags.split(' ')[0] if tags else ''}\n\nDESCRIÇÃO:\n{e['descricao']}\n\n{tags}"
    else:
        corpo = f"LEGENDA:\n{e['titulo']}\n{e['descricao']}\n\n{tags}"
    linhas = [f"{e['episodio']} — {e['plataforma']} — agendar para {e['data']} às {e['hora']} (horário de Brasília)", "",
              corpo.strip(), ""]
    if e.get("pergunta_fixada"):
        linhas += ["COMENTÁRIO FIXADO:", e["pergunta_fixada"], ""]
    linhas += [f"Feito para crianças: {'SIM' if e['feito_para_criancas'] else 'NÃO'} (decisão do dono, plano.json)",
               f"Vídeo: {e['video'] or 'AINDA NÃO MONTADO'}"]
    return "\n".join(linhas) + "\n"


def gravar_envios(envios: list[dict], pasta: str, copiar_video: bool = True) -> list[str]:
    criadas = []
    for e in envios:
        nome = f"{e['data']}_{e['hora'].replace(':', '')}_{e['plataforma']}_{e['episodio']}"
        destino = os.path.join(pasta, nome)
        os.makedirs(destino, exist_ok=True)
        with open(os.path.join(destino, "publicar.json"), "w", encoding="utf8") as fh:
            json.dump(e, fh, ensure_ascii=False, indent=2)
        with open(os.path.join(destino, "publicar.txt"), "w", encoding="utf8") as fh:
            fh.write(texto_para_colar(e))
        if copiar_video and e.get("video"):
            shutil.copy2(e["video"], os.path.join(destino, os.path.basename(e["video"])))
        criadas.append(destino)
    return criadas


def agenda_md(envios: list[dict]) -> str:
    if not envios:
        return "Nenhum envio: não há episódio pronto (com `publicacao` no roteiro e vídeo montado) que falte publicar."
    linhas = ["| Data | Hora | Plataforma | Episódio | Título | Hashtags | Teste | Por quê |", "|---|---|---|---|---|---|---|---|"]
    for e in envios:
        teste = f"{e['teste']['nome']}: {e['teste']['braco']}" if e.get("teste") else "—"
        linhas.append(f"| {e['data']} | {e['hora']} | {e['plataforma']} | {e['episodio']} | {e['titulo']} | "
                      f"{' '.join(e['hashtags'])} | {teste} | {e['motivos']['horario']}; {e['motivos']['titulo']} |")
    sem_video = sorted({e["episodio"] for e in envios if not e.get("video")})
    if sem_video:
        linhas += ["", "Ainda sem vídeo montado: " + ", ".join(sem_video)]
    return "\n".join(linhas)


def registrar_publicado(raiz: str, pasta_envio: str, video_id: str, link: str | None = None) -> dict:
    with open(os.path.join(pasta_envio, "publicar.json"), encoding="utf8") as fh:
        e = json.load(fh)
    caminho = os.path.join(raiz, "metricas", "publicados.json")
    reg = {"publicados": []}
    if os.path.exists(caminho):
        with open(caminho, encoding="utf8") as fh:
            reg = json.load(fh)
    item = {k: e.get(k) for k in ("episodio", "plataforma", "horario", "titulo", "descricao", "hashtags", "teste",
                                  "molde", "gancho", "feito_para_criancas")}
    item.update({"video_id": video_id, "link": link, "registrado_em": dt.datetime.now().strftime("%Y-%m-%d %H:%M")})
    reg["publicados"] = [p for p in reg["publicados"] if not (p.get("episodio") == item["episodio"] and p.get("plataforma") == item["plataforma"])]
    reg["publicados"].append(item)
    with open(caminho, "w", encoding="utf8") as fh:
        json.dump(reg, fh, ensure_ascii=False, indent=2)
    return item
