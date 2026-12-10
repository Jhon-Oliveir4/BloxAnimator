"""Anúncio 3 do FASTFOOD (vertical 1080x1920, 60 fps): tour do lobby + gameplay, com cara de cinema.

O que este script faz:
  - cada tomada: o jogo no meio (4:3, com um zoom lento de 1,0 para 1,07), o próprio vídeo
    desfocado no fundo, o título grande em cima entrando com um "pop";
  - entre as tomadas: transições de 0,3 s (zoom, deslize, flash) em vez de corte seco;
  - a voz: cada fala começa na sua tomada; se a fala for mais longa, ela atravessa o corte,
    e a próxima espera. A legenda embaixo acompanha a fala;
  - o som: o jogo fica baixo e abaixa ainda mais enquanto alguém fala, há um whoosh em cada
    transição e um pop em cada título. O volume final fica em -14 LUFS (TikTok).

Uso:  python montar_v3.py [pasta_das_falas] [nome_final.mp4]
Falas: fala01..fala09 (wav/mp3/m4a) ou um único áudio com as 9 falas e ~1 s de pausa entre elas.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montar_v2 as base  # noqa: E402  (ffmpeg, duração, divisão de um áudio único em falas)

HOME = os.path.expanduser("~")
REC = os.path.join(HOME, r"Videos\Anuncios\FASTFOOD\Gravacoes")
NOVA = os.path.join(REC, "2026-12-09_20-53-12.mp4")    # lobby, Taverna, câmera de trailer
VELHA = os.path.join(REC, "2026-12-09_19-02-44.mp4")   # Le Garfou, tela de vitória
OUT_DIR = base.OUT_DIR
KIT = base.KIT

FALAS = [
    "Isso é um restaurante... ou uma guerra de comida?",
    "Bem-vindo à Rua dos Sabores!",
    "Aqui só entra lenda. Cadê seu nome?",
    "Pisa no círculo e escolhe o mapa!",
    "Solta o prato lá de cima...",
    "...abre o paraquedas na hora certa...",
    "...e manda um míssil no prato do amigo. Sem dó!",
    "Ganhou? Sobe de nível!",
    "O link tá nos comentários. Bora jogar!",
]

# (arquivo, início s, fim s, título, fala que começa nesta tomada (1..9) ou None, transição de entrada)
TOMADAS = [
    (VELHA, 64.3, 67.4, "ISSO É UM RESTAURANTE?!", 1, None),
    (NOVA, 55.0, 58.0, "RUA DOS SABORES", 2, "zoomin"),
    (NOVA, 72.6, 76.4, "HALL DA FAMA", 3, "slideleft"),
    (NOVA, 94.0, 97.6, "VOCÊ ESCOLHE O MAPA", 4, "smoothup"),
    (NOVA, 153.0, 155.8, "SOLTA O PRATO!", 5, "slideleft"),
    (NOVA, 197.2, 200.3, "NA HORA CERTA!", 6, "smoothdown"),
    (NOVA, 177.6, 179.6, "SEM DÓ!", 7, "zoomin"),
    (NOVA, 206.9, 208.7, "SEM DÓ!", None, "fadewhite"),
    (VELHA, 131.4, 134.6, "SUBA DE NÍVEL", 8, "circleopen"),
    (NOVA, 252.0, 256.4, "LINK NOS COMENTÁRIOS!", 9, "zoomin"),
]

T = 0.3              # duração de cada transição
GAME_Y = 540         # topo do jogo (1080x750); a faixa de cima é do título
GAME_H = 750
TITLE_SIZE = 108
CAPTION_SIZE = 64
ZOOM = 0.07          # zoom lento dentro de cada tomada


def run(args, cwd):
    r = subprocess.run([base.FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *args], cwd=cwd)
    if r.returncode:
        sys.exit(f"ffmpeg falhou ({r.returncode})")


def write(work, name, text):
    with open(os.path.join(work, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def tomada(i, src, ini, fim, titulo, work):
    dur = fim - ini
    lines = textwrap.wrap(titulo, 13, break_long_words=False)
    write(work, f"t{i}.txt", "\n".join(lines))
    title_h = len(lines) * TITLE_SIZE * 1.1
    title_y = int((GAME_Y - title_h) / 2) + 15
    pop = "min(t/0.2\\,1)"
    grow = f"(1+{ZOOM}*t/{dur:.3f})"
    video = (
        # as gravações têm 38-40 px pretos em cima e embaixo: fora
        "[0:v]crop=1920:1000:0:40,split[a][b];"
        "[a]scale=-2:1920,crop=1080:1920,gblur=sigma=30,eq=brightness=-0.18:saturation=1.3[bg];"
        f"[b]crop=1440:1000:240:0,scale=w='trunc(1080*{grow}/2)*2':h=-2:eval=frame,"
        f"crop=1080:{GAME_H}[fg];"
        f"[bg][fg]overlay=0:{GAME_Y}[v0];"
        # moldura fina e sombra embaixo do jogo
        f"[v0]drawbox=x=0:y={GAME_Y - 4}:w=1080:h=4:color=0xFFD400@0.9:t=fill,"
        f"drawbox=x=0:y={GAME_Y + GAME_H}:w=1080:h=4:color=0xFFD400@0.9:t=fill[v1];"
        f"[v1]drawtext=fontfile=title.ttf:textfile=t{i}.txt:fontsize={TITLE_SIZE}:fontcolor=0xFFD400:"
        f"borderw=10:bordercolor=0x2A1200:shadowcolor=black@0.6:shadowx=0:shadowy=8:line_spacing=6:"
        f"text_align=center:x=(w-text_w)/2:y={title_y}+50*(1-{pop}):alpha={pop}[vout]"
    )
    audio = "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.5[aout]"
    run(["-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", src,
         "-filter_complex", video + ";" + audio, "-map", "[vout]", "-map", "[aout]",
         "-r", "60", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", f"seg{i}.mp4"], work)
    return dur


def main():
    falas_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KIT, r"audio\narracao-v2-capcut")
    nome = sys.argv[2] if len(sys.argv) > 2 else "FASTFOOD_v3_9x16.mp4"
    work = tempfile.mkdtemp(prefix="fastfood_v3_")
    shutil.copy(os.path.join(base.FONTS, "LuckiestGuy-Regular.ttf"), os.path.join(work, "title.ttf"))
    shutil.copy(os.path.join(base.FONTS, "LilitaOne-Regular.ttf"), os.path.join(work, "caption.ttf"))
    for sfx in ("whoosh.wav", "pop.wav"):
        shutil.copy(os.path.join(KIT, "audio", "sfx", sfx), os.path.join(work, sfx))
    vozes = base.achar_falas(falas_dir, len(FALAS), work)
    dur_voz = [base.duracao(v) for v in vozes]

    # 0. Cada fala cabe nas suas tomadas (a dela e as seguintes sem fala): se não couber,
    #    a última tomada do grupo vai mais longe na gravação.
    tomadas = [list(t) for t in TOMADAS]
    k = 0
    while k < len(tomadas):
        fala = tomadas[k][4]
        j = k + 1
        while j < len(tomadas) and tomadas[j][4] is None:
            j += 1
        if fala is not None:
            grupo = sum(t[2] - t[1] for t in tomadas[k:j]) - T * (j - k - 1)
            falta = dur_voz[fala - 1] + 0.55 - grupo
            if falta > 0:
                tomadas[j - 1][2] += falta
                print(f"fala {fala} mais longa: tomada {j} vai até {tomadas[j - 1][2]:.1f}s")
        k = j

    # Onde cada tomada começa na linha do tempo final (as transições se sobrepõem)
    durs = [t[2] - t[1] for t in tomadas]
    starts = [0.0]
    for d in durs[:-1]:
        starts.append(starts[-1] + d - T)

    # Quando cada fala toca: no começo da sua tomada, mas nunca por cima da fala anterior
    voz_ini = []
    fim_anterior = 0.0
    for idx, (_, _, _, _, fala, _) in enumerate(tomadas):
        if fala is None:
            continue
        t0 = max(starts[idx] + (0.15 if idx else 0.05), fim_anterior + 0.12)
        voz_ini.append((fala, t0))
        fim_anterior = t0 + dur_voz[fala - 1]
    sobra = fim_anterior + 0.6 - (starts[-1] + durs[-1])
    if sobra > 0:   # a última fala ainda toca: a última tomada vai mais longe
        tomadas[-1][2] += sobra
        durs[-1] += sobra
    total = starts[-1] + durs[-1]

    # 1. Tomadas, uma por uma
    for i, (src, ini, fim, titulo, _, _) in enumerate(tomadas, 1):
        print(f"tomada {i}/{len(tomadas)}: {titulo} ({fim - ini:.1f} s)")
        tomada(i, src, ini, fim, titulo, work)

    # 2. Junta as tomadas com as transições
    inputs = []
    for i in range(1, len(tomadas) + 1):
        inputs += ["-i", f"seg{i}.mp4"]
    vchain, achain = [], []
    vprev, aprev, acc = "[0:v]", "[0:a]", 0.0
    for k in range(1, len(tomadas)):
        acc += durs[k - 1] - T
        kind = tomadas[k][5] or "fade"
        vchain.append(f"{vprev}[{k}:v]xfade=transition={kind}:duration={T}:offset={acc:.3f}[v{k}]")
        achain.append(f"{aprev}[{k}:a]acrossfade=d={T}[a{k}]")
        vprev, aprev = f"[v{k}]", f"[a{k}]"
    run([*inputs, "-filter_complex", ";".join(vchain + achain), "-map", vprev, "-map", aprev,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "juntas.mp4"], work)

    # 3. Legendas, vozes, efeitos e volume final
    caps = []
    for n, (fala, t0) in enumerate(voz_ini):
        t1 = voz_ini[n + 1][1] - 0.05 if n + 1 < len(voz_ini) else total
        write(work, f"c{fala}.txt", "\n".join(textwrap.wrap(FALAS[fala - 1], 24)))
        caps.append(
            f"drawtext=fontfile=caption.ttf:textfile=c{fala}.txt:fontsize={CAPTION_SIZE}:fontcolor=white:"
            f"borderw=7:bordercolor=black:line_spacing=4:text_align=center:x=(w-text_w)/2:"
            f"y={GAME_Y + GAME_H + 60}:enable='between(t\\,{t0:.2f}\\,{t1:.2f})'"
        )
    args = ["-i", "juntas.mp4"]
    for v in vozes:
        args += ["-i", v]
    n_voz = len(vozes)
    args += ["-i", "whoosh.wav", "-i", "pop.wav"]
    w_idx, p_idx = n_voz + 1, n_voz + 2
    st = "aformat=sample_rates=48000:channel_layouts=stereo"
    parts = [f"[0:v]{','.join(caps)}[vout]"]
    vlabels = []
    for fala, t0 in voz_ini:
        ms = int(t0 * 1000)
        parts.append(f"[{fala}:a]{st},volume=2.4,adelay={ms}:all=1[n{fala}]")
        vlabels.append(f"[n{fala}]")
    parts.append(f"{''.join(vlabels)}amix=inputs={len(vlabels)}:normalize=0,apad,asplit[voz1][voz2]")
    parts.append(f"[0:a]{st}[g]")
    parts.append("[g][voz1]sidechaincompress=threshold=0.008:ratio=20:attack=10:release=400[gd]")
    cortes = [s - T / 2 for s in starts[1:]]
    sfx = []
    for k, c in enumerate(cortes):
        parts.append(f"[{w_idx}:a]{st},volume=0.45,adelay={int(max(c - 0.2, 0) * 1000)}:all=1[w{k}]")
        sfx.append(f"[w{k}]")
    for k, s in enumerate(starts):
        parts.append(f"[{p_idx}:a]{st},volume=0.35,adelay={int((s + 0.05) * 1000)}:all=1[p{k}]")
        sfx.append(f"[p{k}]")
    parts.append(f"[gd][voz2]{''.join(sfx)}amix=inputs={2 + len(sfx)}:normalize=0:duration=first,"
                 "loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, nome)
    run([*args, "-filter_complex", ";".join(parts), "-map", "[vout]", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "60",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], work)
    shutil.rmtree(work, ignore_errors=True)
    print(f"pronto ({total:.1f} s): {out}")


if __name__ == "__main__":
    main()
