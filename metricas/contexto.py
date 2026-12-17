"""Índice local das referências. Executar na raiz do projeto."""
import hashlib
import json
import sys
from pathlib import Path


def resumo():
    fonte = Path("metricas/referencias.json").read_bytes()
    chave = hashlib.sha256(fonte).hexdigest()
    pasta = Path("saida/metricas")
    pasta.mkdir(exist_ok=True, parents=True)
    cache = pasta / "referencias-top.json"
    if cache.exists() and json.loads(cache.read_bytes())["sha256"] == chave:
        return cache
    dados = json.loads(fonte)
    top = {}
    for canal in dados["canais"]:
        videos = [v for v in canal["videos"] if v.get("visualizacoes") is not None]
        if videos:
            maior = max(videos, key=lambda v: v["visualizacoes"])
            top[canal["canal"]] = {k: maior.get(k) for k in ("titulo", "url", "visualizacoes", "duracao_s")}
    cache.write_text(json.dumps(dict(sha256=chave, coleta=dados["coletado_em"], top=top),
                                ensure_ascii=False, indent=2), encoding="utf8")
    return cache


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    print(resumo().read_text(encoding="utf8"))
