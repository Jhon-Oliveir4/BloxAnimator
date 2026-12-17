"""Contrato comum do compilador e da agenda."""
import math
import unicodedata

LIMITES = {"youtube": 180, "tiktok": 3600, "instagram": 180}
ATIVAS = ("O Contador", "Nesse Mundo")


def reservada(ep):
    nome = " ".join(str(x) for x in (ep.get("serie"), (ep.get("publicacao") or {}).get("serie"),
                                      ep.get("episodio"), ep.get("titulo")))
    chave = "".join(c for c in unicodedata.normalize("NFD", nome.lower()) if c.isalnum())
    return bool(ATIVAS) and ("familiablitz" in chave or "amaquinadosdesejos" in chave)


def erros(ep, segundos):
    if reservada(ep):
        yield "Família Blitz reservada até a conclusão das séries atuais"
    formato = ep.get("formato", "principal")
    if formato not in ("principal", "meme", "divulgacao", "teste"):
        yield "formato desconhecido"
    if not math.isfinite(segundos) or segundos <= 0:
        yield "duração inválida"
    if ep.get("teste") or formato == "teste":
        return
    if formato == "principal" and segundos < 61:
        yield "principal exige 61 s ou mais. Reavalie a narrativa ou faça um meme, sem esticar planos"
    destinos = ep.get("destinos", ["youtube", "tiktok"])
    if not isinstance(destinos, list) or not destinos:
        yield "destinos deve ser uma lista não vazia"
        return
    for destino in destinos:
        if not isinstance(destino, str) or destino not in LIMITES:
            yield f"destino desconhecido: {destino}"
        elif segundos > LIMITES[destino]:
            yield f"{destino}: excede {LIMITES[destino]} s"
