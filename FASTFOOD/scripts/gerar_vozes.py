"""Gera as falas do anúncio com as vozes neurais gratuitas da Microsoft (edge-tts, sem login).

Uso:  python gerar_vozes.py [voz] [pasta_de_saida]
  voz: pt-BR-AntonioNeural (padrão), pt-BR-FranciscaNeural ou pt-BR-ThalitaMultilingualNeural
As falas são as mesmas de montar_v3.py (FALAS), na mesma ordem: fala01.mp3 ... fala09.mp3.
Instalar uma vez:  python -m pip install --user edge-tts
"""
import asyncio
import os
import sys

import edge_tts

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montar_v3  # noqa: E402

RATE = "+12%"     # um pouco mais rápido: ritmo de TikTok
PITCH = "+2Hz"    # um pouco mais animado


async def main():
    voz = sys.argv[1] if len(sys.argv) > 1 else "pt-BR-AntonioNeural"
    nome = voz.split("-")[2].replace("Neural", "").replace("Multilingual", "").lower()
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(montar_v3.KIT, "audio", f"narracao-v3-{nome}")
    os.makedirs(out, exist_ok=True)
    for i, texto in enumerate(montar_v3.FALAS, 1):
        # as reticências do roteiro viram pausa curta (vírgula), para a fala não arrastar
        falado = texto.strip(".").replace("...", ",")
        if texto.endswith("?") or texto.endswith("!"):
            falado = falado if falado[-1] in "?!" else falado + texto[-1]
        arquivo = os.path.join(out, f"fala{i:02d}.mp3")
        await edge_tts.Communicate(falado, voz, rate=RATE, pitch=PITCH).save(arquivo)
        print(f"ok {arquivo}: {falado}")


if __name__ == "__main__":
    asyncio.run(main())
