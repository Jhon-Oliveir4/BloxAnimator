"""Prepara a biblioteca de sons: mede o ponto de ataque e o pico de cada arquivo e escreve sons/sons.json (trava 6).

Uso:  python montagem/preparar_sons.py [pasta]     (padrão: sons/)

Organização da pasta (o nome vira o nome do som no roteiro):
  sons/impacto/tombo_1.wav, sons/impacto/tombo_2.wav  ->  "impacto/tombo" (o compilador sorteia entre as variações)
  sons/passo/madeira_1.ogg ...                        ->  "passo/madeira"
  sons/ambiente/casa_dia.ogg                          ->  "ambiente/casa_dia"
Categorias (a 1ª pasta) e a camada de volume de cada uma: docs/04, seção 3, e montagem/estilo.json.

O ataque é o primeiro instante em que o som passa de 30 dB abaixo do pico: é esse ponto, e não o começo do arquivo,
que a montagem encaixa no tempo do evento. Nenhum arquivo é alterado.
"""
from __future__ import annotations

import array
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import conferir_gravacao as cg  # noqa: E402

TAXA = 48000
EXTENSOES = (".wav", ".ogg", ".mp3", ".flac")


def medir(amostras: array.array) -> dict:
    pico = max((abs(v) for v in amostras), default=0.0)
    if pico <= 0:
        return {"ataque": 0.0, "pico_db": -120.0, "dur": round(len(amostras) / TAXA, 4)}
    limiar = pico * 10 ** (-30 / 20)
    ataque = next(i for i, v in enumerate(amostras) if abs(v) >= limiar)
    return {"ataque": round(ataque / TAXA, 5), "pico_db": round(20 * math.log10(pico), 2), "dur": round(len(amostras) / TAXA, 4)}


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    pasta = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "sons"))
    sons = {}
    for raiz, pastas, arquivos in os.walk(pasta):
        pastas.sort()
        for nome in sorted(arquivos):
            if not nome.lower().endswith(EXTENSOES):
                continue
            caminho = os.path.join(raiz, nome)
            chave = os.path.relpath(caminho, pasta).replace("\\", "/").rsplit(".", 1)[0]
            x = None if cg.tem_ffmpeg() else cg.ler_wav(caminho, canais=1, taxa=TAXA)
            if x is None:
                r = cg.rodar([cg.FFMPEG, "-v", "error", "-i", caminho, "-ac", "1", "-ar", str(TAXA), "-f", "f32le", "-"])
                if r.returncode != 0:
                    print(f"  ignorado (não abriu): {chave}")
                    continue
                x = array.array("f")
                x.frombytes(r.stdout[: len(r.stdout) // 4 * 4])
            sons[chave] = {"arquivo": caminho, **medir(x)}
            if sons[chave]["ataque"] > 0.03:
                print(f"  {chave}: {sons[chave]['ataque'] * 1000:.0f} ms de silêncio no começo (a montagem compensa)")
    destino = os.path.join(pasta, "sons.json")
    with open(destino, "w", encoding="utf8", newline="\n") as f:
        json.dump(sons, f, ensure_ascii=False, indent=1, sort_keys=True)
    print(f"{len(sons)} sons medidos -> {destino}")


if __name__ == "__main__":
    main()
