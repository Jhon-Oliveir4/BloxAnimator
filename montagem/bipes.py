"""Voz em bipes: gera a fala de um personagem e devolve o tempo de cada bipe.

Regras: docs/02-elenco.md (seção 4) e docs/04-sonoplastia-e-animacao.md (seção 5).
- Um bipe a cada `every` letras, numa melodia feita da própria frase: sobe na pergunta, fica mais alta na exclamação,
  desce na afirmação.
- Som macio: filtro que corta os agudos (onda quadrada pura é estridente). O eco curto de sala entra na montagem.
- Variação com semente fixa: gerar de novo dá o mesmo som (o compilador depende disso para os tempos).

Só usa a biblioteca padrão do Python.
"""
from __future__ import annotations

import math
import random
import struct
import wave

TAXA = 48000


def _onda(timbre: str, fase: float) -> float:
    x = fase % 1.0
    if timbre == "quadrada":
        return 1.0 if x < 0.5 else -1.0
    if timbre == "triangular":
        return 4 * x - 1 if x < 0.5 else 3 - 4 * x
    if timbre == "serra":
        return 2 * x - 1
    return math.sin(2 * math.pi * x)  # senoide, latido e miado


def _letras(texto: str) -> int:
    return sum(1 for c in texto if c.isalnum())


def perfil_efetivo(voz: dict, perfil: str) -> dict:
    """Junta a voz do personagem com o perfil da fala (normal, pergunta, grito, brava, sussurro)."""
    v = dict(voz)
    if perfil == "brava" and "brava" in voz:
        v.update(voz["brava"])
    if perfil == "grito":
        v["pitch"] = v["pitch"] * 1.15
        v["every"] = 1 if v.get("every", 0) else 0
        v["letter"] = v["letter"] * 0.85
    if perfil == "sussurro":
        v["pitch"] = v["pitch"] * 0.92
    return v


def tempos_dos_bipes(texto: str, voz: dict, perfil: str = "normal") -> list[float]:
    """Instantes (s, a partir do começo da fala) em que cada bipe começa. Não depende do sorteio."""
    v = perfil_efetivo(voz, perfil)
    if v["timbre"] in ("latido", "miado"):
        n = 1 if _letras(texto) <= 3 else 2
        return [i * (v["length"] + 0.12) for i in range(n)]
    every = max(1, int(v["every"]))
    n = max(1, math.ceil(_letras(texto) / every))
    passo = v["letter"] * every
    # pausa nas palavras: um respiro de meio bipe a cada espaço
    tempos, t, contador = [], 0.0, 0
    palavras = [p for p in texto.split() if any(c.isalnum() for c in p)]
    for palavra in palavras:
        for _ in range(max(1, math.ceil(_letras(palavra) / every))):
            if contador >= n:
                break
            tempos.append(round(t, 4))
            t += passo
            contador += 1
        t += passo * 0.5
    return tempos or [0.0]


def duracao(texto: str, voz: dict, perfil: str = "normal") -> float:
    v = perfil_efetivo(voz, perfil)
    tempos = tempos_dos_bipes(texto, voz, perfil)
    return round(tempos[-1] + v["length"], 4)


def sintetizar(texto: str, voz: dict, tom_base: float, perfil: str = "normal", semente: int = 0) -> list[float]:
    """Amostras mono (-1 a 1) a 48 kHz."""
    v = perfil_efetivo(voz, perfil)
    tempos = tempos_dos_bipes(texto, voz, perfil)
    sorteio = random.Random(semente)
    total = int((tempos[-1] + v["length"] + 0.05) * TAXA)
    saida = [0.0] * total
    n = len(tempos)
    final = texto.strip()[-1:] if texto.strip() else "."
    for i, t0 in enumerate(tempos):
        pos = i / max(1, n - 1)
        # melodia: arco suave + final conforme a pontuação
        contorno = math.sin(pos * math.pi) * 0.5
        if final == "?":
            contorno += pos * 1.2
        elif final == "!":
            contorno += 0.6
        else:
            contorno -= pos * 0.6
        variacao = sorteio.uniform(-1, 1)
        freq = tom_base * v["pitch"] * (1 + v["melody"] * (contorno + 0.35 * variacao))
        freq *= 1 + sorteio.uniform(-v["jitter"], v["jitter"])
        timbre = v["timbre"]
        comp = v["length"]
        inicio = int(t0 * TAXA)
        tamanho = int(comp * TAXA)
        fase = 0.0
        filtro = 0.0
        alfa = 1 - math.exp(-2 * math.pi * 5000 / TAXA)  # corta acima de ~5 kHz
        for k in range(tamanho):
            idx = inicio + k
            if idx >= total:
                break
            tt = k / TAXA
            f = freq
            if timbre == "latido":  # "uóf": duas notas que caem
                f = freq * (1.25 if tt < comp * 0.35 else 0.85)
            elif timbre == "miado":  # "miau": sobe e desce numa curva só
                f = freq * (0.8 + 0.55 * math.sin(math.pi * min(1.0, tt / comp)))
            fase += f / TAXA
            bruto = _onda(timbre, fase)
            filtro += alfa * (bruto - filtro)
            ataque = min(1.0, tt / 0.004)
            soltura = min(1.0, (comp - tt) / 0.018)
            saida[idx] += filtro * ataque * max(0.0, soltura) * 0.5
    pico = max((abs(a) for a in saida), default=0) or 1.0
    return [a / pico * 0.9 for a in saida]


def bipe_sync(duracao_s: float = 0.05, freq: float = 1000.0) -> list[float]:
    """Bipe seco do teste de sincronia (EP000): ataque instantâneo, para medir sem ambiguidade."""
    n = int(duracao_s * TAXA)
    return [0.9 * math.sin(2 * math.pi * freq * k / TAXA) * (1 if k < n - 48 else (n - k) / 48) for k in range(n)]


def salvar_wav(caminho: str, amostras: list[float]) -> None:
    with wave.open(caminho, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAXA)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, a)) * 32767)) for a in amostras))
