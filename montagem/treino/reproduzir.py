"""Recria o mestre de referência em saída isolada, sem modificar o MP4 aprovado."""
import argparse
from pathlib import Path
import subprocess
import sys

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previa", action="store_true")
    args = parser.parse_args()
    raiz_saida = RAIZ / "saida" / "referencia"
    destino = raiz_saida / "TREINO"
    destino.mkdir(parents=True, exist_ok=True)

    def executar(*cmd):
        subprocess.run(cmd, cwd=destino, check=True)

    if args.previa:
        executar(sys.executable, AQUI / "filme.py", "previa")
        print(destino / "prova.jpg")
        return

    sys.path.insert(0, str(AQUI.parent))
    from compilar_episodio import compilar_arquivo
    comp, _ = compilar_arquivo(str(RAIZ / "episodios/TREINO.json"), None, True, str(raiz_saida))
    if comp["erros"] or comp["duracao"] != 11.2 or comp["fps"] != 60:
        raise SystemExit(f"Verifique a linha do tempo da referência. {comp['erros']}")
    executar(sys.executable, AQUI / "som.py")
    executar(sys.executable, AQUI / "filme.py")
    executar("ffmpeg", "-v", "error", "-y", "-i", "video.mp4", "-i", "mix.wav",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
             "TREINO-v1.mp4")
    print(destino / "TREINO-v1.mp4")


if __name__ == "__main__":
    main()
