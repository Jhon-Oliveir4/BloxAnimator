"""Diz de qual quadro o render precisa recomeçar, comparando o ensaio novo com o que gerou o último render.

Uso:  py -3.12 -I montagem/emendar_render.py <EP>

Lê saida/<EP>/cena.json (ensaio novo) e saida/<EP>/<EP>_render_cena.json (cena do último render completo, guardada
pelo renderizar_cena.py). Acha o primeiro instante em que alguma peça ou a câmera ficou em outro lugar e volta até o
corte de câmera anterior: dali para trás o vídeo antigo vale. Imprime o quadro e o comando para o Studio:
    require(game.ServerStorage.BloxAnimator.RenderizarCena:Clone()).Comecar(60, <quadro>)
O renderizar_cena.py grava só os quadros novos e, no /fim, emenda com os antigos (o vídeo anterior fica em
<EP>_render_anterior.mp4).

Por que no corte de câmera: o corte já é uma troca brusca de imagem, então a emenda não aparece.
"""
from __future__ import annotations

import bisect
import json
import math
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 60
LIMITE = 0.35  # studs: o tempo de cada ensaio varia ~1 quadro; abaixo disso é a mesma cena
SALTO_CORTE = 1.5  # studs de câmera de uma amostra para a outra = corte (o mesmo critério do RenderizarCena)


def carregar(caminho: str) -> dict:
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def posicoes(a: list, n: int) -> list[tuple]:
    """Câmera e posição de cada peça numa amostra."""
    pts = [tuple(a[3:6])]
    for i in range(n):
        j = 15 + i * 12
        pts.append(tuple(a[j:j + 3]))
    return pts


def eh_corte(a: list, b: list) -> bool:
    """Troca de plano entre duas amostras: a câmera pulou de lugar, mudou o zoom ou virou de uma vez."""
    olhar_a, olhar_b = (-a[5 + 3], -a[8 + 3], -a[11 + 3]), (-b[5 + 3], -b[8 + 3], -b[11 + 3])
    giro = math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(olhar_a, olhar_b))))))
    return math.dist(a[3:6], b[3:6]) > SALTO_CORTE or abs(a[2] - b[2]) > 1 or giro > 12


def achar_quadro(nova: dict, velha: dict) -> tuple[int | None, str]:
    if nova["pecas"] != velha["pecas"]:
        return 0, "a lista de peças mudou: render completo"
    n = len(nova["pecas"])
    An, Av = nova["amostras"], velha["amostras"]
    t0n, t0v = An[0][0], Av[0][0]
    tv = [a[0] - t0v for a in Av]
    diferente = None
    for a in An:
        t = a[0] - t0n
        k = min(bisect.bisect_left(tv, t), len(Av) - 1)
        # a amostra velha mais parecida entre as vizinhas (o tempo de cada ensaio balança um pouco)
        menor = min(max(math.dist(p, q) for p, q in zip(posicoes(a, n), posicoes(Av[j], n)))
                    for j in range(max(0, k - 2), min(len(Av), k + 3)))
        if menor > LIMITE:
            diferente = t
            break
    if diferente is None:
        return None, "nada mudou: o render atual vale"
    # último corte de câmera até o instante diferente
    corte = 0.0
    for a, b in zip(An, An[1:]):
        if b[0] - t0n > diferente:
            break
        if eh_corte(a, b):
            corte = b[0] - t0n
    quadro = math.ceil(corte * FPS)
    total = math.floor((An[-1][0] - t0n) * FPS)
    return quadro, (f"muda em {diferente:.2f} s; corte de câmera em {corte:.2f} s -> recomeçar no quadro {quadro} "
                    f"(renderiza {total - quadro + 1} de {total + 1} quadros)")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    ep = sys.argv[1]
    pasta = os.path.join(RAIZ, "saida", ep)
    velha_c = os.path.join(pasta, f"{ep}_render_cena.json")
    if not os.path.exists(velha_c) or not os.path.exists(os.path.join(pasta, f"{ep}_render.mp4")):
        print("sem render anterior guardado: render completo (quadro 0)")
        return
    quadro, nota = achar_quadro(carregar(os.path.join(pasta, "cena.json")), carregar(velha_c))
    print(nota)
    if quadro:
        print(f"Studio: require(game.ServerStorage.BloxAnimator.RenderizarCena:Clone()).Comecar(60, {quadro})")


if __name__ == "__main__":
    main()
