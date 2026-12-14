"""Gera a biblioteca de sons do BloxAnimator por síntese: nada é baixado, tudo é nosso (sem licença de terceiros).

Uso:  python montagem/gerar_sons.py [pasta]      (padrão: sons/)
Depois: python montagem/preparar_sons.py         (mede o ataque de cada arquivo e escreve sons/sons.json)

- Semente fixa: gerar de novo dá exatamente os mesmos arquivos, em qualquer computador.
- Os sons curtos têm 4 variações cada (docs/04, seção 2: nunca o mesmo som duas vezes seguidas).
- Estilo de desenho animado, como as referências: impactos com corpo grave, whooshes de ar filtrado, passos curtos, "boing",
  brilho, ambiente e música em loop. Para som realista (porta, água, multidão), troque ou some arquivos de bancos CC0 na
  mesma pasta, com o nome da categoria, e registre a origem no sons/LICENCAS.md.
Só usa a biblioteca padrão do Python.
"""
from __future__ import annotations

import math
import os
import random
import struct
import sys
import wave

TAXA = 48000
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARIACOES = 4


# =====================================================================================================================
# Ferramentas de síntese (listas de float, -1 a 1)
# =====================================================================================================================
def n(seg: float) -> int:
    return max(1, int(seg * TAXA))


def silencio(seg: float) -> list[float]:
    return [0.0] * n(seg)


def ruido(seg: float, r: random.Random) -> list[float]:
    return [r.uniform(-1, 1) for _ in range(n(seg))]


def tom(seg: float, f0: float, f1: float | None = None, forma: str = "seno", curva: float = 1.0) -> list[float]:
    """Tom com a frequência indo de f0 a f1 (curva > 1 cai rápido no começo)."""
    f1 = f0 if f1 is None else f1
    total = n(seg)
    fase, saida = 0.0, []
    for i in range(total):
        p = (i / total) ** (1 / curva)
        f = f0 + (f1 - f0) * p
        fase += f / TAXA
        x = fase % 1.0
        if forma == "seno":
            v = math.sin(2 * math.pi * x)
        elif forma == "triangulo":
            v = 4 * x - 1 if x < 0.5 else 3 - 4 * x
        elif forma == "quadrada":
            v = 1.0 if x < 0.5 else -1.0
        else:
            v = 2 * x - 1
        saida.append(v)
    return saida


def envelope(x: list[float], ataque: float = 0.002, queda: float = 0.1, sustenta: float = 0.0) -> list[float]:
    """Ataque linear e queda exponencial (queda = tempo para cair ~63 %)."""
    a, s = n(ataque), n(sustenta)
    saida = []
    for i, v in enumerate(x):
        if i < a:
            g = i / a
        elif i < a + s:
            g = 1.0
        else:
            g = math.exp(-(i - a - s) / (queda * TAXA))
        saida.append(v * g)
    return saida


def passa_baixa(x: list[float], corte: float) -> list[float]:
    alfa = 1 - math.exp(-2 * math.pi * corte / TAXA)
    y, saida = 0.0, []
    for v in x:
        y += alfa * (v - y)
        saida.append(y)
    return saida


def passa_alta(x: list[float], corte: float) -> list[float]:
    baixa = passa_baixa(x, corte)
    return [a - b for a, b in zip(x, baixa)]


def faixa(x: list[float], centro: float, q: float = 1.0) -> list[float]:
    """Passa-faixa (biquad, receita RBJ)."""
    w = 2 * math.pi * centro / TAXA
    alfa = math.sin(w) / (2 * q)
    b0, b2, a0, a1, a2 = alfa, -alfa, 1 + alfa, -2 * math.cos(w), 1 - alfa
    x1 = x2 = y1 = y2 = 0.0
    saida = []
    for v in x:
        y = (b0 * v + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1, y2, y1 = x1, v, y1, y
        saida.append(y)
    return saida


def faixa_variavel(x: list[float], c0: float, c1: float, q: float = 1.5) -> list[float]:
    """Passa-faixa com o centro andando de c0 a c1 (o 'vuuush' do whoosh)."""
    total = len(x)
    x1 = x2 = y1 = y2 = 0.0
    saida = []
    for i, v in enumerate(x):
        p = i / total
        c = c0 * (c1 / c0) ** p
        w = 2 * math.pi * c / TAXA
        alfa = math.sin(w) / (2 * q)
        b0, b2, a0, a1, a2 = alfa, -alfa, 1 + alfa, -2 * math.cos(w), 1 - alfa
        y = (b0 * v + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1, y2, y1 = x1, v, y1, y
        saida.append(y)
    return saida


def somar(*partes: tuple[list[float], float, float]) -> list[float]:
    """(sinal, ganho, começo em s) -> soma."""
    total = max(n(c) + len(s) for s, _, c in partes)
    saida = [0.0] * total
    for s, g, c in partes:
        k = n(c) if c > 0 else 0
        for i, v in enumerate(s):
            saida[k + i] += v * g
    return saida


def eco(x: list[float], atraso: float, ganho: float, vezes: int = 3) -> list[float]:
    partes = [(x, 1.0, 0.0)] + [(x, ganho ** k, atraso * k) for k in range(1, vezes + 1)]
    return somar(*partes)


def normalizar(x: list[float], pico: float = 0.89) -> list[float]:
    m = max((abs(v) for v in x), default=0.0) or 1.0
    return [v / m * pico for v in x]


def suavizar_fim(x: list[float], seg: float = 0.01) -> list[float]:
    k = min(len(x), n(seg))
    return x[:-k] + [v * (1 - i / k) for i, v in enumerate(x[-k:])] if k else x


def loop_suave(x: list[float], cruz: float = 0.25) -> list[float]:
    """Emenda o fim no começo (para ambiente e música repetirem sem clique)."""
    k = n(cruz)
    corpo, fim = x[:-k], x[-k:]
    for i in range(k):
        a = i / k
        corpo[i] = corpo[i] * a + fim[i] * (1 - a)
    return corpo


# =====================================================================================================================
# Sons (cada função recebe um sorteio com semente e devolve as amostras)
# =====================================================================================================================
def impacto_tombo(r):  # corpo caindo no chão: baque grave + poeira
    corpo = envelope(tom(0.5, 95 * r.uniform(0.9, 1.1), 42, "seno", 3), 0.001, 0.12)
    baque = envelope(passa_baixa(ruido(0.3, r), 900), 0.001, 0.04)
    poeira = envelope(passa_alta(ruido(0.4, r), 2500), 0.01, 0.08)
    return somar((corpo, 1.0, 0), (baque, 0.8, 0), (poeira, 0.12, 0.02))


def impacto_revelacao(r):  # "tum" grave de revelação, com cauda
    sub = envelope(tom(1.6, 62 * r.uniform(0.95, 1.05), 38, "seno", 2), 0.002, 0.45)
    ataque = envelope(passa_baixa(ruido(0.1, r), 1800), 0.001, 0.015)
    harm = envelope(tom(1.2, 124, 76, "triangulo", 2), 0.002, 0.2)
    return eco(somar((sub, 1.0, 0), (ataque, 0.6, 0), (harm, 0.25, 0)), 0.09, 0.25, 2)


def impacto_tapa_testa(r):  # tapa: estalo curto e médio
    estalo = envelope(faixa(ruido(0.15, r), 1800 * r.uniform(0.85, 1.15), 0.9), 0.0005, 0.018)
    corpo = envelope(tom(0.1, 260, 140, "seno", 2), 0.0005, 0.02)
    return somar((estalo, 1.0, 0), (corpo, 0.5, 0))


def impacto_brilho_heroi(r):  # brilho: arpejo cintilante subindo
    base = 880 * r.uniform(0.95, 1.05)
    notas = [base, base * 1.26, base * 1.5, base * 2.0]
    partes = [(envelope(tom(0.6, f, f * 1.01, "seno"), 0.002, 0.18), 0.5, i * 0.045) for i, f in enumerate(notas)]
    partes.append((envelope(passa_alta(ruido(0.5, r), 6000), 0.01, 0.12), 0.08, 0))
    return eco(somar(*partes), 0.07, 0.35, 3)


def impacto_bonk(r):  # "bonk" de desenho: madeira oca
    f = 520 * r.uniform(0.9, 1.1)
    corpo = envelope(tom(0.35, f, f * 0.55, "triangulo", 3), 0.0005, 0.06)
    clique = envelope(faixa(ruido(0.05, r), 3000, 2), 0.0003, 0.006)
    return somar((corpo, 1.0, 0), (clique, 0.5, 0))


def impacto_boing(r):  # mola
    f = 220 * r.uniform(0.9, 1.1)
    x = tom(0.7, f, f * 2.6, "seno", 0.6)
    vib = [v * (1 + 0.5 * math.sin(2 * math.pi * 14 * i / TAXA)) for i, v in enumerate(x)]
    return envelope(vib, 0.003, 0.25)


def impacto_pof(r):  # almofada / pancada fofa
    return envelope(passa_baixa(ruido(0.3, r), 700 * r.uniform(0.8, 1.2)), 0.004, 0.05)


def movimento_whoosh(r, dur, c0, c1):
    x = faixa_variavel(ruido(dur, r), c0 * r.uniform(0.85, 1.15), c1 * r.uniform(0.85, 1.15), 1.2)
    total = len(x)
    return [v * math.sin(math.pi * i / total) ** 1.6 for i, v in enumerate(x)]


def movimento_whoosh_curto(r):
    return movimento_whoosh(r, 0.28, 500, 2600)


def movimento_whoosh_forte(r):
    return movimento_whoosh(r, 0.5, 300, 3200)


def passo(r, corte, ressoa, dur=0.12):
    clique = envelope(passa_baixa(ruido(dur, r), corte * r.uniform(0.85, 1.15)), 0.0008, dur / 5)
    corpo = envelope(tom(dur, ressoa * r.uniform(0.9, 1.1), ressoa * 0.7, "seno", 2), 0.001, dur / 6)
    return somar((clique, 1.0, 0), (corpo, 0.5, 0))


def passo_madeira(r):
    return passo(r, 2200, 180)


def passo_piso(r):
    return somar((passo(r, 5000, 240, 0.08), 1.0, 0), (envelope(passa_alta(ruido(0.05, r), 4000), 0.0005, 0.008), 0.4, 0))


def passo_grama(r):
    return envelope(faixa(ruido(0.18, r), 2600 * r.uniform(0.8, 1.2), 0.6), 0.01, 0.05)


def passo_tapete(r):
    return envelope(passa_baixa(ruido(0.12, r), 600), 0.004, 0.03)


def passo_aterrissa(r):
    return somar((passo(r, 1200, 110, 0.25), 1.0, 0), (envelope(passa_baixa(ruido(0.2, r), 400), 0.002, 0.06), 0.7, 0))


def passo_batida_pe(r):
    return passo(r, 1600, 140, 0.18)


def objetos_almofada(r):
    return somar((envelope(passa_baixa(ruido(0.4, r), 500), 0.01, 0.09), 1.0, 0),
                 (envelope(faixa(ruido(0.3, r), 1500, 0.7), 0.02, 0.06), 0.25, 0.03))


def objetos_porta_batida(r):
    return somar((passo(r, 900, 85, 0.45), 1.0, 0), (envelope(faixa(ruido(0.1, r), 2500, 3), 0.0005, 0.01), 0.3, 0))


def objetos_clique(r):
    return envelope(faixa(ruido(0.04, r), 4200 * r.uniform(0.9, 1.1), 3), 0.0002, 0.004)


def interface_notificacao(r):
    a = envelope(tom(0.25, 1320, None, "seno"), 0.002, 0.07)
    b = envelope(tom(0.35, 1760, None, "seno"), 0.002, 0.1)
    return somar((a, 0.7, 0), (b, 0.7, 0.09))


def interface_erro(r):
    return envelope(passa_baixa(tom(0.4, 180, 120, "quadrada"), 2000), 0.003, 0.15)


def interface_pop(r):
    return envelope(tom(0.12, 600 * r.uniform(0.9, 1.1), 1400, "seno", 0.5), 0.001, 0.03)


def ambiente_casa_dia(r):  # zumbido de geladeira + ar da sala + tique-taque leve
    dur = 12.0
    ar = passa_baixa(ruido(dur, r), 1200)
    zumbido = [0.25 * math.sin(2 * math.pi * 60 * i / TAXA) + 0.1 * math.sin(2 * math.pi * 120 * i / TAXA) for i in range(n(dur))]
    tique = []
    for k in range(int(dur)):
        tique.append((envelope(faixa(ruido(0.02, r), 3500, 4), 0.0003, 0.003), 0.25, k + 0.5))
    return loop_suave(somar((ar, 1.0, 0), (zumbido, 0.15, 0), *tique))


def ambiente_quintal(r):  # vento leve + passarinhos esparsos
    dur = 14.0
    vento = faixa_variavel(ruido(dur, r), 300, 700, 0.7)
    partes = [(vento, 1.0, 0)]
    t = 0.6
    while t < dur - 1:
        f = r.uniform(2600, 4200)
        canto = envelope(tom(0.09, f, f * r.uniform(1.1, 1.4), "seno"), 0.005, 0.03)
        for k in range(r.randint(2, 4)):
            partes.append((canto, 0.12, t + k * 0.11))
        t += r.uniform(1.2, 2.8)
    return loop_suave(somar(*partes))


def ambiente_noite(r):  # grilos
    dur = 12.0
    partes = [(passa_baixa(ruido(dur, r), 500), 0.5, 0)]
    t = 0.0
    while t < dur - 0.5:
        f = r.uniform(4200, 4800)
        grilo = envelope(tom(0.05, f, None, "seno"), 0.003, 0.015)
        for k in range(3):
            partes.append((grilo, 0.3, t + k * 0.06))
        t += r.uniform(0.35, 0.8)
    return loop_suave(somar(*partes))


NOTAS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def nota(nome: str) -> float:
    return 440 * 2 ** ((NOTAS[nome[0]] + 12 * (int(nome[-1]) - 4) - 9 + (1 if "#" in nome else 0)) / 12)


def musica(r, melodia, baixo, bpm, forma_mel="triangulo", vezes=2):
    batida = 60 / bpm
    partes = []
    t = 0.0
    for _ in range(vezes):
        for nm, d in melodia:
            if nm != "-":
                partes.append((passa_baixa(envelope(tom(d * batida, nota(nm), None, forma_mel), 0.004, d * batida * 0.6), 4500),
                               0.32, t))
            t += d * batida
    total = t
    t = 0.0
    while t < total - 1e-6:
        for nm in baixo:
            partes.append((envelope(tom(batida, nota(nm), None, "seno"), 0.004, batida * 0.5), 0.45, t))
            t += batida
    k = 0
    t = 0.0
    while t < total - 1e-6:
        if k % 2 == 0:
            partes.append((envelope(tom(0.18, 110, 45, "seno", 3), 0.001, 0.05), 0.5, t))
        else:
            partes.append((envelope(passa_alta(ruido(0.12, r), 1500), 0.001, 0.035), 0.18, t))
        partes.append((envelope(passa_alta(ruido(0.05, r), 7000), 0.0005, 0.01), 0.08, t + batida / 2))
        t += batida
        k += 1
    return loop_suave(somar(*partes), 0.05)


def musica_leve(r):
    mel = [("C5", 0.5), ("E5", 0.5), ("G5", 0.5), ("E5", 0.5), ("F5", 0.5), ("A5", 0.5), ("G5", 1),
           ("E5", 0.5), ("D5", 0.5), ("C5", 0.5), ("D5", 0.5), ("E5", 1), ("-", 1),
           ("C5", 0.5), ("E5", 0.5), ("G5", 0.5), ("C6", 0.5), ("B5", 0.5), ("G5", 0.5), ("A5", 1),
           ("G5", 0.5), ("E5", 0.5), ("D5", 0.5), ("E5", 0.5), ("C5", 1), ("-", 1)]
    return musica(r, mel, ["C3", "C3", "F2", "F2", "G2", "G2", "C3", "C3"], 120)


def musica_suspense(r):
    mel = [("A4", 1), ("-", 0.5), ("C5", 0.5), ("B4", 1), ("-", 1), ("A4", 1), ("-", 0.5), ("D#5", 0.5), ("E5", 2)]
    return musica(r, mel, ["A2", "A2", "A2", "A2", "G#2", "G#2", "G#2", "G#2"], 96, "seno")


def musica_epica(r):
    mel = [("D5", 0.75), ("D5", 0.25), ("F5", 0.5), ("A5", 1), ("G5", 0.5), ("F5", 0.5), ("E5", 1),
           ("D5", 0.75), ("D5", 0.25), ("A5", 0.5), ("D6", 1), ("C6", 0.5), ("A5", 0.5), ("D5", 1)]
    return musica(r, mel, ["D2", "D2", "A#2", "A#2", "C3", "C3", "A2", "A2"], 132, "quadrada")


# nome do som -> (função, variações)
CATALOGO = {
    "impacto/tombo": (impacto_tombo, VARIACOES),
    "impacto/revelacao": (impacto_revelacao, VARIACOES),
    "impacto/tapa_testa": (impacto_tapa_testa, VARIACOES),
    "impacto/brilho_heroi": (impacto_brilho_heroi, VARIACOES),
    "impacto/bonk": (impacto_bonk, VARIACOES),
    "impacto/boing": (impacto_boing, VARIACOES),
    "impacto/pof": (impacto_pof, VARIACOES),
    "movimento/whoosh_curto": (movimento_whoosh_curto, VARIACOES),
    "movimento/whoosh_forte": (movimento_whoosh_forte, VARIACOES),
    "passo/madeira": (passo_madeira, 6),
    "passo/piso": (passo_piso, 6),
    "passo/grama": (passo_grama, 6),
    "passo/tapete": (passo_tapete, 6),
    "passo/aterrissa": (passo_aterrissa, VARIACOES),
    "passo/batida_pe": (passo_batida_pe, VARIACOES),
    "objetos/almofada": (objetos_almofada, VARIACOES),
    "objetos/porta_batida": (objetos_porta_batida, VARIACOES),
    "objetos/clique": (objetos_clique, VARIACOES),
    "interface/notificacao": (interface_notificacao, 1),
    "interface/erro": (interface_erro, 1),
    "interface/pop": (interface_pop, VARIACOES),
    "ambiente/casa_dia": (ambiente_casa_dia, 1),
    "ambiente/quintal": (ambiente_quintal, 1),
    "ambiente/noite": (ambiente_noite, 1),
    "musica/leve": (musica_leve, 1),
    "musica/suspense": (musica_suspense, 1),
    "musica/epica": (musica_epica, 1),
}


def salvar(caminho: str, x: list[float]) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with wave.open(caminho, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAXA)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, v)) * 32767)) for v in x))


def arquivos_do_catalogo(pasta: str) -> list[tuple[str, str, int]]:
    """(nome do som, caminho, índice da variação)."""
    saida = []
    for nome, (_, vezes) in CATALOGO.items():
        for k in range(1, vezes + 1):
            sufixo = f"_{k}" if vezes > 1 else ""
            saida.append((nome, os.path.join(pasta, nome.replace("/", os.sep) + sufixo + ".wav"), k))
    return saida


def gerar(pasta: str, apenas: set[str] | None = None) -> int:
    feitos = 0
    for nome, caminho, k in arquivos_do_catalogo(pasta):
        if apenas and nome not in apenas:
            continue
        func = CATALOGO[nome][0]
        semente = sum(ord(c) for c in nome) * 101 + k
        x = normalizar(suavizar_fim(func(random.Random(semente))))
        salvar(caminho, x)
        feitos += 1
    return feitos


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    pasta = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "sons"))
    total = gerar(pasta)
    print(f"{total} arquivos em {len(CATALOGO)} sons -> {pasta}")
    print("Agora: python montagem/preparar_sons.py")


if __name__ == "__main__":
    main()
