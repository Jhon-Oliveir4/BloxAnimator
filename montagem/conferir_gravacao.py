"""Confere uma gravação de short antes da montagem.

Uso:  python conferir_gravacao.py <gravacao.mp4> [--json saida.json]

O que confere (guia: docs/05-camera-efeitos-e-gravacao.md, seção 3):
1. Formato do arquivo: codec, tamanho, quadros por segundo (o esperado é 60).
2. A claquete: o primeiro quadro branco que o Studio mostra (studio/Claquete.luau).
   - O retângulo branco é exatamente a área do jogo (sem as barras do Studio): vira o recorte da montagem.
   - O quadro dele é o tempo zero do episódio: o som se alinha por ele.
3. A qualidade: o recorte em pé (9:16) tem de ter pelo menos 1080x1920 pixels; acima disso, a redução deixa mais nítido.
4. Trancos: quadro repetido no meio de um movimento (o Studio ou o OBS não deram conta). Pose parada de propósito não
   conta, porque ali os vizinhos também estão parados.

Precisa do FFmpeg (o mesmo dos anúncios). Não usa biblioteca extra do Python.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys

FFMPEG = shutil.which("ffmpeg") or os.path.join(
    os.environ.get("LOCALAPPDATA", ""),
    r"Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe",
)
FFPROBE = shutil.which("ffprobe") or os.path.join(os.path.dirname(FFMPEG), "ffprobe.exe")

BRANCO = 230            # brilho (0 a 255) a partir do qual o pixel conta como branco da claquete
CLAQUETE_MIN = 0.25     # a claquete ocupa pelo menos 25 % da imagem
PROCURA_SEGUNDOS = 15   # a claquete tem de aparecer nos primeiros 15 s
REDUCAO = 8             # a procura da claquete roda numa imagem 8 vezes menor (rápido)
PARADO = 0.08           # diferença média abaixo disto: o quadro é igual ao anterior
MEXENDO = 0.6           # diferença média acima disto: há movimento
ALVO_L, ALVO_A = 1080, 1920


def tem_ffmpeg() -> bool:
    return os.path.exists(FFMPEG) or shutil.which("ffmpeg") is not None


def ler_wav(caminho: str, canais: int = 1, taxa: int = 48000):
    """WAV PCM 16 bits na taxa pedida, sem FFmpeg (reserva para testar a biblioteca neste computador).

    Devolve array('f') intercalado com 'canais' canais, ou None se o arquivo não for desse tipo.
    """
    import array
    import wave
    try:
        with wave.open(caminho) as w:
            if w.getsampwidth() != 2 or w.getframerate() != taxa:
                return None
            ch = w.getnchannels()
            bruto = array.array("h")
            bruto.frombytes(w.readframes(w.getnframes()))
    except (wave.Error, EOFError):
        return None
    saida = array.array("f")
    for i in range(0, len(bruto) - ch + 1, ch):
        quadro = [bruto[i + c] / 32768 for c in range(ch)]
        if canais == 1:
            saida.append(sum(quadro) / ch)
        else:
            saida.extend([quadro[0], quadro[-1]])
    return saida


# ---------- partes puras (testáveis sem FFmpeg) ----------

def caixa_branca(pixels: bytes, largura: int, altura: int, limiar: int = BRANCO) -> tuple[int, int, int, int] | None:
    """Acha o retângulo branco numa imagem em tons de cinza (1 byte por pixel).

    Devolve (x, y, largura, altura) ou None. Linhas e colunas contam como da claquete quando mais da metade
    delas é branca, o que ignora textos e ícones claros soltos na barra do Studio.
    """
    if largura <= 0 or altura <= 0 or len(pixels) < largura * altura:
        return None
    linhas = [0] * altura
    colunas = [0] * largura
    for y in range(altura):
        base = y * largura
        for x in range(largura):
            if pixels[base + x] >= limiar:
                linhas[y] += 1
                colunas[x] += 1
    ys = [y for y in range(altura) if linhas[y] > max(linhas) * 0.5] if max(linhas) else []
    xs = [x for x in range(largura) if colunas[x] > max(colunas) * 0.5] if max(colunas) else []
    if not ys or not xs:
        return None
    x0, x1, y0, y1 = xs[0], xs[-1], ys[0], ys[-1]
    w, h = x1 - x0 + 1, y1 - y0 + 1
    if w * h < CLAQUETE_MIN * largura * altura:
        return None
    return x0, y0, w, h


def fracao_branca(pixels: bytes, limiar: int = BRANCO) -> float:
    if not pixels:
        return 0.0
    return sum(1 for p in pixels if p >= limiar) / len(pixels)


def recorte_9x16(x: int, y: int, w: int, h: int) -> tuple[int, int, int, int]:
    """O maior retângulo 9:16 centrado dentro da área do jogo, com medidas pares (o H.264 pede par)."""
    if w * 16 > h * 9:          # mais largo que 9:16: corta dos lados
        nh = h - h % 2
        nw = (nh * 9 // 16) // 2 * 2
    else:                       # mais alto: corta em cima e embaixo
        nw = w - w % 2
        nh = (nw * 16 // 9) // 2 * 2
    nx = x + (w - nw) // 2
    ny = y + (h - nh) // 2
    return nx, ny, nw, nh


def trancos(difs: list[float], fps: float) -> list[float]:
    """Segundos em que um quadro repetiu no meio de um movimento (o vizinho de antes e o de depois se mexem)."""
    achados = []
    for i in range(1, len(difs) - 1):
        if difs[i] < PARADO and difs[i - 1] > MEXENDO and difs[i + 1] > MEXENDO:
            achados.append(round(i / fps, 3))
    return achados


def ler_difs(texto: str) -> list[float]:
    """Lê as linhas 'lavfi.signalstats.YAVG=1.23' que o filtro metadata=print do FFmpeg escreve."""
    difs = []
    for linha in texto.splitlines():
        if "lavfi.signalstats.YAVG=" in linha:
            difs.append(float(linha.split("=", 1)[1]))
    return difs


def fps_de(texto: str) -> float:
    if "/" in texto:
        a, b = texto.split("/", 1)
        return float(a) / float(b) if float(b) else 0.0
    return float(texto or 0)


# ---------- partes que chamam o FFmpeg ----------

def rodar(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, check=False)


def sondar(arquivo: str) -> dict:
    r = rodar([FFPROBE, "-v", "error", "-select_streams", "v:0",
               "-show_entries", "stream=codec_name,width,height,avg_frame_rate,nb_frames:format=duration,size,bit_rate",
               "-of", "json", arquivo])
    if r.returncode != 0:
        sys.exit("Não consegui ler o vídeo: " + r.stderr.decode(errors="replace"))
    d = json.loads(r.stdout)
    s, f = d["streams"][0], d["format"]
    return {
        "codec": s.get("codec_name"),
        "largura": int(s["width"]),
        "altura": int(s["height"]),
        "fps": round(fps_de(s.get("avg_frame_rate", "0")), 3),
        "duracao": float(f.get("duration", 0)),
        "megabits": round(int(f.get("bit_rate", 0)) / 1e6, 1),
    }


def achar_claquete(arquivo: str, info: dict) -> dict | None:
    lw, la = info["largura"] // REDUCAO, info["altura"] // REDUCAO
    r = rodar([FFMPEG, "-v", "error", "-t", str(PROCURA_SEGUNDOS), "-i", arquivo, "-an",
               "-vf", f"scale={lw}:{la},format=gray", "-f", "rawvideo", "-"])
    tamanho = lw * la
    quadro = None
    for n in range(len(r.stdout) // tamanho):
        if fracao_branca(r.stdout[n * tamanho:(n + 1) * tamanho]) >= CLAQUETE_MIN:
            quadro = n
            break
    if quadro is None:
        return None
    # A caixa exata sai do quadro em tamanho cheio.
    r = rodar([FFMPEG, "-v", "error", "-i", arquivo, "-an", "-vf", f"select=eq(n\\,{quadro}),format=gray",
               "-frames:v", "1", "-f", "rawvideo", "-"])
    caixa = caixa_branca(r.stdout, info["largura"], info["altura"])
    if caixa is None:
        return None
    return {"quadro": quadro, "segundo": round(quadro / info["fps"], 3), "area_do_jogo": caixa}


def medir_trancos(arquivo: str, inicio: float, fps: float) -> list[float]:
    filtro = ("scale=270:-2,format=gray,tblend=all_mode=difference,signalstats,"
              "metadata=print:key=lavfi.signalstats.YAVG:file=-")
    r = rodar([FFMPEG, "-v", "error", "-ss", str(inicio), "-i", arquivo, "-an", "-vf", filtro, "-f", "null", "-"])
    return [round(t + inicio, 3) for t in trancos(ler_difs(r.stdout.decode(errors="replace")), fps)]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("gravacao")
    p.add_argument("--json", help="salva o resultado (recorte e tempo zero) para a montagem")
    a = p.parse_args()

    info = sondar(a.gravacao)
    problemas: list[str] = []
    print(f"Arquivo: {info['largura']}x{info['altura']}, {info['fps']} quadros/s, {info['codec']}, "
          f"{info['duracao']:.1f} s, {info['megabits']} Mbit/s")
    if abs(info["fps"] - 60) > 0.5:
        problemas.append(f"a gravação está a {info['fps']} quadros/s; o esperado é 60")

    claq = achar_claquete(a.gravacao, info)
    resultado: dict = {"arquivo": os.path.abspath(a.gravacao), **info}
    inicio = 0.0
    if claq is None:
        problemas.append(f"claquete não encontrada nos primeiros {PROCURA_SEGUNDOS} s (sem ela não há recorte nem tempo zero)")
    else:
        x, y, w, h = claq["area_do_jogo"]
        rx, ry, rw, rh = recorte_9x16(x, y, w, h)
        fator = rh / ALVO_A
        inicio = claq["segundo"]
        print(f"Claquete: quadro {claq['quadro']} ({inicio} s). Área do jogo: {w}x{h} em ({x},{y})")
        print(f"Recorte 9:16: {rw}x{rh} em ({rx},{ry}) -> reduzido {fator:.2f} vez para {ALVO_L}x{ALVO_A}")
        if fator < 1:
            problemas.append(f"o recorte tem só {rw}x{rh}: menor que {ALVO_L}x{ALVO_A}, a imagem vai esticar e borrar")
        resultado.update({"tempo_zero": inicio, "quadro_zero": claq["quadro"],
                          "recorte": {"x": rx, "y": ry, "w": rw, "h": rh},
                          "ffmpeg_recorte": f"crop={rw}:{rh}:{rx}:{ry},scale={ALVO_L}:{ALVO_A}:flags=lanczos",
                          "reducao": round(fator, 3)})

    lista = medir_trancos(a.gravacao, inicio + 0.2, info["fps"] or 60)
    resultado["trancos"] = lista
    if lista:
        mostra = ", ".join(f"{t:.2f}" for t in lista[:12]) + (" ..." if len(lista) > 12 else "")
        problemas.append(f"{len(lista)} tranco(s) nos segundos: {mostra}")
    else:
        print("Trancos: nenhum")

    resultado["problemas"] = problemas
    if a.json:
        with open(a.json, "w", encoding="utf8", newline="\n") as f:
            json.dump(resultado, f, ensure_ascii=False, indent=2)
    if problemas:
        print("\nPROBLEMAS:")
        for item in problemas:
            print(" -", item)
        sys.exit(1)
    print("\nGravação aprovada.")


if __name__ == "__main__":
    main()
