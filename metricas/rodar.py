"""Junta as peças: lê as planilhas, analisa, monta a agenda e grava o relatório (e, se pedido, as pastas de envio)."""
from __future__ import annotations

import datetime as dt
import json
import os

import agenda as AG
import analise as A
import relatorio as R
import radar


def carregar_plano(raiz: str) -> dict:
    with open(os.path.join(raiz, "metricas", "plano.json"), encoding="utf8") as fh:
        return json.load(fh)


def rodar(raiz: str, criar_pastas: bool = False, inicio: dt.date | None = None, exigir_video: bool = True) -> dict:
    plano = carregar_plano(raiz)
    res = A.analisar(raiz)
    episodios = A.carregar_episodios(os.path.join(raiz, "episodios"))
    envios = AG.montar_agenda(raiz, plano, res, episodios, inicio, exigir_video)
    md = AG.agenda_md(envios)
    saida = os.path.join(raiz, "saida", "metricas")
    caminhos = R.gravar(res, plano.get("metas", {}), plano, saida, md)
    caminhos["pauta"] = radar.gerar(raiz, res, saida)
    pastas = []
    if criar_pastas and envios:
        pastas = AG.gravar_envios(envios, os.path.join(raiz, plano.get("pasta_envios", "envios")))
    return {"videos": len(res["videos"]), "jovens": len(res["jovens"]), "envios": envios, "pastas": pastas,
            "avisos": res["avisos"], **caminhos}
