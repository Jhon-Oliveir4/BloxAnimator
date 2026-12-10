"""Trailer do jogo em 1920x1080, 60 fps: lobby + gameplay, cortes na batida da trilha original.

  - cada tomada: recorte 16:9 sem os botões do Roblox (canto de cima à esquerda) e sem as
    faixas pretas da gravação, com um zoom lento (alternando: aproxima, afasta);
  - transições curtas centradas na batida; flash branco no drop (20 s) e escurecido no final;
  - cartelas de texto grandes que entram e saem com fade e um leve deslize;
  - som: trilha_trailer_original.wav (compor_trilha.py) + o som do jogo baixo + whooshes.
    Volume final em -14 LUFS (YouTube / página do Roblox).
Uso:  python montar_trailer.py [nome_final.mp4] [--sem-texto]
"""
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montar_v2 as base  # noqa: E402

HOME = os.path.expanduser("~")
REC = os.path.join(HOME, r"Videos\Anuncios\FASTFOOD\Gravacoes")
N = os.path.join(REC, "2026-12-09_20-53-12.mp4")   # lobby, Taverna
O = os.path.join(REC, "2026-12-09_19-02-44.mp4")   # Le Garfou, vitória
KIT = base.KIT
MUSICA = os.path.join(KIT, r"audio\musica\trilha_trailer_original.wav")
NOME_DO_JOGO = "FASTFOOD"

# (arquivo, segundo da gravação que cai NA batida, duração na linha do tempo, transição de entrada)
TOMADAS = [
    (N, 54.0, 4.0, None),          # 0  voo pela rua (título)
    (N, 72.6, 4.0, "fade"),        # 4  Hall da Fama
    (N, 82.5, 4.0, "fade"),        # 8  janelas da votação
    (N, 95.0, 2.0, "fade"),        # 12 pisa no círculo
    (O, 30.0, 2.0, "fade"),        # 14 o salão: a partida vai começar
    (N, 196.3, 2.0, "fade"),       # 16 prato saindo do mezanino
    (N, 198.3, 2.0, "fade"),       # 18 paraquedas abrindo
    (O, 65.0, 2.0, "fadewhite"),   # 20 DROP: pizza de paraquedas
    (O, 48.0, 2.0, "fade"),        # 22 chefs no mezanino
    (N, 178.3, 1.0, "fade"),       # 24 míssil saindo
    (N, 207.0, 1.5, "fade"),       # 25 impacto
    (O, 77.0, 1.5, "fade"),        # 26.5 paraquedas descendo
    (N, 153.5, 2.0, "fade"),       # 28 estrelas
    (O, 81.0, 2.0, "fade"),        # 30 mesas
    (O, 38.0, 2.0, "fade"),        # 32 salão inteiro
    (O, 57.0, 2.0, "fade"),        # 34 mezanino
    (O, 89.0, 2.0, "fade"),        # 36 paraquedas
    (O, 131.4, 2.0, "fade"),       # 38 vitória
    (N, 252.4, 8.5, "fadeblack"),  # 40 lobby: cartela final
]
TRANS = {"fade": 0.2, "fadewhite": 0.3, "fadeblack": 0.4}

# (texto, entra s, sai s, tamanho, y)  — y em fração da altura (meio do texto)
TEXTOS = [
    (NOME_DO_JOGO, 0.35, 3.75, 230, 0.44),
    ("UM JOGO NO ROBLOX", 1.0, 3.75, 64, 0.60),
    ("SUBA NO HALL DA FAMA", 4.3, 7.75, 96, 0.80),
    ("ESCOLHA O MAPA", 8.3, 11.75, 96, 0.80),
    ("SOLTE O PRATO...", 16.1, 17.9, 96, 0.80),
    ("...ABRA O PARAQUEDAS!", 18.1, 19.9, 96, 0.80),
    ("NA HORA CERTA!", 20.15, 21.9, 110, 0.80),
    ("MÍSSIL!", 24.05, 25.4, 140, 0.78),
    ("ESTRELAS!", 28.05, 29.9, 120, 0.80),
    ("VALE TUDO!", 32.05, 33.9, 120, 0.80),
    ("VENÇA!", 38.05, 39.85, 140, 0.78),
    (NOME_DO_JOGO, 40.6, 48.5, 220, 0.42),
    ("JOGUE AGORA NO ROBLOX", 41.4, 48.5, 80, 0.60),
]

ZOOM = 0.06


def run(args, cwd):
    r = subprocess.run([base.FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *args], cwd=cwd)
    if r.returncode:
        sys.exit(f"ffmpeg falhou ({r.returncode})")


def main():
    sem_texto = "--sem-texto" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--sem-texto"]
    nome = args[0] if args else ("FASTFOOD_Trailer_1080p_sem_texto.mp4" if sem_texto else "FASTFOOD_Trailer_1080p.mp4")
    global TOMADAS, TEXTOS
    if sem_texto:
        TEXTOS = []
        TOMADAS = TOMADAS[:-1] + [(N, 62.0, 8.5, "fadeblack")]  # final: voo pela rua, sem interface
    work = tempfile.mkdtemp(prefix="fastfood_trailer_")
    shutil.copy(os.path.join(base.FONTS, "LuckiestGuy-Regular.ttf"), os.path.join(work, "title.ttf"))
    shutil.copy(os.path.join(KIT, r"audio\sfx\whoosh.wav"), os.path.join(work, "whoosh.wav"))
    shutil.copy(MUSICA, os.path.join(work, "musica.wav"))

    starts, t = [], 0.0
    for _, _, slot, _ in TOMADAS:
        starts.append(t)
        t += slot
    total = t
    tr = [TRANS.get(x[3], 0.0) if x[3] else 0.0 for x in TOMADAS] + [0.0]

    # 1. Tomadas (cada uma começa meia transição antes da sua batida e termina meia depois)
    lens = []
    for i, (src, beat_src, slot, _) in enumerate(TOMADAS):
        pre, post = tr[i] / 2, tr[i + 1] / 2
        length = pre + slot + post
        lens.append(length)
        grow = f"(1+{ZOOM}*t/{length:.3f})" if i % 2 == 0 else f"(1+{ZOOM}*(1-t/{length:.3f}))"
        video = (
            "[0:v]crop=1672:940:240:44,"
            f"scale=w='trunc(1920*{grow}/2)*2':h=-2:eval=frame,crop=1920:1080,setsar=1[vout]"
        )
        audio = "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.35[aout]"
        print(f"tomada {i + 1}/{len(TOMADAS)} em {starts[i]:.1f}s")
        run(["-ss", f"{beat_src - pre:.3f}", "-t", f"{length:.3f}", "-i", src,
             "-filter_complex", video + ";" + audio, "-map", "[vout]", "-map", "[aout]",
             "-r", "60", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", f"seg{i}.mp4"], work)

    # 2. Junta com as transições centradas na batida
    inputs = []
    for i in range(len(TOMADAS)):
        inputs += ["-i", f"seg{i}.mp4"]
    vchain, achain = [], []
    vprev, aprev = "[0:v]", "[0:a]"
    for k in range(1, len(TOMADAS)):
        d = tr[k]
        off = starts[k] - d / 2
        vchain.append(f"{vprev}[{k}:v]xfade=transition={TOMADAS[k][3]}:duration={d}:offset={off:.3f}[v{k}]")
        achain.append(f"{aprev}[{k}:a]acrossfade=d={d}[a{k}]")
        vprev, aprev = f"[v{k}]", f"[a{k}]"
    run([*inputs, "-filter_complex", ";".join(vchain + achain), "-map", vprev, "-map", aprev,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "juntas.mp4"], work)

    # 3. Cartelas, escurecido do título e do final, trilha e volume final
    vf = [] if sem_texto else [
        "drawbox=x=0:y=0:w=iw:h=ih:color=black@0.35:t=fill:enable='lt(t\\,3.9)'",
        "eq=brightness='-0.22*min(max((t-40.2)/0.6\\,0)\\,1)':saturation='1-0.35*min(max((t-40.2)/0.6\\,0)\\,1)':eval=frame",
    ]
    vf.append(f"fade=t=in:st=0:d=0.5,fade=t=out:st={total - 0.8:.2f}:d=0.8")
    for n, (texto, a, b, size, y) in enumerate(TEXTOS):
        with open(os.path.join(work, f"x{n}.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
        fade = f"min(min((t-{a})/0.18\\,1)\\,max(({b}-t)/0.18\\,0))"
        vf.append(
            f"drawtext=fontfile=title.ttf:textfile=x{n}.txt:fontsize={size}:fontcolor=0xFFD400:"
            f"borderw={max(6, size // 11)}:bordercolor=0x2A1200:shadowcolor=black@0.6:shadowx=0:shadowy={size // 14}:"
            f"x=(w-text_w)/2:y=h*{y}-text_h/2+30*(1-min((t-{a})/0.25\\,1)):alpha='{fade}':"
            f"enable='between(t\\,{a}\\,{b})'"
        )
    st = "aformat=sample_rates=48000:channel_layouts=stereo"
    parts = [f"[0:v]{','.join(vf)}[vout]", f"[0:a]{st}[g]", f"[1:a]{st},atrim=0:{total:.3f}[m]"]
    sfx = []
    for k, s in enumerate([4.0, 8.0, 12.0, 20.0, 40.0]):
        parts.append(f"[2:a]{st},volume=0.5,adelay={int((s - 0.25) * 1000)}:all=1[w{k}]")
        sfx.append(f"[w{k}]")
    parts.append(f"[m][g]{''.join(sfx)}amix=inputs={2 + len(sfx)}:normalize=0:duration=first,"
                 f"afade=t=out:st={total - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    out_dir = os.path.join(HOME, r"Videos\Anuncios\FASTFOOD\Exportados")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, nome)
    run(["-i", "juntas.mp4", "-i", "musica.wav", "-i", "whoosh.wav", "-filter_complex", ";".join(parts),
         "-map", "[vout]", "-map", "[aout]", "-t", f"{total:.3f}",
         "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "60",
         "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", out], work)
    shutil.rmtree(work, ignore_errors=True)
    print(f"pronto ({total:.1f} s): {out}")


if __name__ == "__main__":
    main()
