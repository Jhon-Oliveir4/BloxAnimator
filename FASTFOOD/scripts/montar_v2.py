"""Monta o anúncio vertical (1080x1920) do FASTFOOD com FFmpeg, sem cortar o jogo.

Layout de cada tomada (o formato de gameplay que se vê no TikTok):
  - fundo: o próprio vídeo ampliado, desfocado e escurecido;
  - meio: o jogo em 4:3 (1080x810), quase inteiro;
  - em cima: título grande; embaixo: a fala em legenda.
Som: a narração fica na frente, o som do jogo abaixa sozinho enquanto alguém fala
(sidechain) e o volume final é normalizado em -14 LUFS (padrão do TikTok).

Uso:  python montar_v2.py [pasta_das_falas] [nome_do_arquivo_final]
As falas são fala01.wav ... fala08.wav, na ordem de TOMADAS.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap

HOME = os.path.expanduser("~")
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIP = os.path.join(HOME, r"Videos\Anuncios\FASTFOOD\Gravacoes\2026-12-09_19-02-44.mp4")
OUT_DIR = os.path.join(HOME, r"Videos\Anuncios\FASTFOOD\Exportados")
FONTS = os.path.join(os.environ["LOCALAPPDATA"], r"Microsoft\Windows\Fonts")
FFMPEG = shutil.which("ffmpeg") or os.path.join(
    os.environ["LOCALAPPDATA"],
    r"Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe",
)

# (início s, fim s, título, legenda da fala)  — segundos da gravação 19-02-44
TOMADAS = [
    (65, 69, "PIZZA DE PARAQUEDAS?!", "Já viu uma pizza cair de paraquedas?"),
    (4, 7, "RUA DOS SABORES", "Bem-vindo à Rua dos Sabores!"),
    (40, 44, "SOLTE O PRATO!", "Solte o prato lá de cima..."),
    (51, 55.3, "ACERTE A MESA!", "e acerte a mesa antes dos outros chefs!"),
    (76, 81, "NA HORA CERTA = ESTRELAS", "Paraquedas na hora certa? Estrelas pra você!"),
    (94, 98, "MÍSSIL! ESCUDO!", "Míssil, escudo... vale tudo!"),
    (108, 113.5, "SUBA DE NÍVEL", "Ganhe XP, suba de nível e libere visuais novos."),
    (131, 139, "JOGUE COM OS AMIGOS!", "Chama os amigos e joga FASTFOOD no Roblox!"),
]

GAME_Y = 520          # topo do jogo; faixa de cima (0-520) fica para o título
TITLE_SIZE = 104
CAPTION_SIZE = 56


def run(args, cwd):
    r = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *args], cwd=cwd)
    if r.returncode:
        sys.exit(f"ffmpeg falhou ({r.returncode})")


def tomada(i, ini, fim, titulo, legenda, fala, work):
    dur = fim - ini
    title_lines = textwrap.wrap(titulo, 13)
    with open(os.path.join(work, f"t{i}.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(title_lines))
    with open(os.path.join(work, f"c{i}.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(textwrap.wrap(legenda, 26)))
    title_h = len(title_lines) * TITLE_SIZE * 1.15
    title_y = int((GAME_Y - title_h) / 2) + 10
    pop = "min(t/0.18\\,1)"   # entra deslizando e aparecendo em 0,18 s
    video = (
        "[0:v]split[a][b];"
        "[a]scale=-2:1920,crop=1080:1920,gblur=sigma=28,eq=brightness=-0.15:saturation=1.25[bg];"
        "[b]crop=1440:1080,scale=1080:810[fg];"
        f"[bg][fg]overlay=0:{GAME_Y}[v0];"
        f"[v0]drawtext=fontfile=title.ttf:textfile=t{i}.txt:fontsize={TITLE_SIZE}:fontcolor=0xFFD400:"
        f"borderw=9:bordercolor=0x2A1200:line_spacing=4:text_align=center:x=(w-text_w)/2:"
        f"y={title_y}+40*(1-{pop}):alpha={pop}[v1];"
        f"[v1]drawtext=fontfile=caption.ttf:textfile=c{i}.txt:fontsize={CAPTION_SIZE}:fontcolor=white:"
        f"borderw=6:bordercolor=black:line_spacing=2:text_align=center:x=(w-text_w)/2:y={GAME_Y + 810 + 50}:"
        f"enable=gte(t\\,0.15)[vout]"
    )
    st = "aformat=sample_rates=48000:channel_layouts=stereo"
    audio = (
        f"[0:a]{st},volume=0.30[g];"
        f"[1:a]{st},adelay=150:all=1,volume=2.6,apad,asplit[n1][n2];"
        "[g][n1]sidechaincompress=threshold=0.008:ratio=20:attack=10:release=400:makeup=1[gd];"
        f"[2:a]{st},volume=0.5[w];"
        "[gd][n2][w]amix=inputs=3:normalize=0:duration=first[aout]"
    )
    run([
        "-ss", str(ini), "-t", f"{dur:.3f}", "-i", CLIP, "-i", fala, "-i", "whoosh.wav",
        "-filter_complex", video + ";" + audio, "-map", "[vout]", "-map", "[aout]",
        "-r", "60", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", f"seg{i}.mp4",
    ], work)


AUDIO_EXT = (".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac")


def duracao(path):
    probe = os.path.join(os.path.dirname(FFMPEG), "ffprobe.exe")
    r = subprocess.run([probe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def dividir_em_falas(arquivo, n, work):
    """Corta um único áudio (as falas em sequência, com uma pausa entre elas) nas n pausas mais longas."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", arquivo, "-af", "silencedetect=noise=-38dB:d=0.3",
                        "-f", "null", "-"], capture_output=True, text=True)
    pausas = []
    ini = None
    for linha in r.stderr.splitlines():
        if "silence_start:" in linha:
            ini = float(linha.split("silence_start:")[1].split()[0])
        elif "silence_end:" in linha and ini is not None:
            fim = float(linha.split("silence_end:")[1].split()[0])
            if ini > 0.05:                      # ignora o silêncio do começo
                pausas.append((fim - ini, ini, fim))
            ini = None
    if len(pausas) < n - 1:
        sys.exit(f"Achei só {len(pausas) + 1} falas em {arquivo}; deixe uma pausa de ~1 s entre as {n} falas.")
    cortes = sorted(sorted(pausas, reverse=True)[: n - 1], key=lambda c: c[1])   # mais longas, em ordem
    pontos = [0.0] + [(c[1] + c[2]) / 2 for c in cortes] + [duracao(arquivo)]
    saidas = []
    for k in range(n):
        out = os.path.join(work, f"fala{k + 1:02d}.wav")
        run(["-ss", f"{pontos[k]:.3f}", "-to", f"{pontos[k + 1]:.3f}", "-i", arquivo,
             "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse", out], work)
        saidas.append(out)
    return saidas


def achar_falas(pasta, n, work):
    """fala01..falaNN em qualquer formato de áudio; ou, se houver um único áudio na pasta, divide ele."""
    arquivos = [f for f in os.listdir(pasta) if f.lower().endswith(AUDIO_EXT)]
    falas = []
    for k in range(1, n + 1):
        achou = [f for f in arquivos if os.path.splitext(f)[0].lower() == f"fala{k:02d}"]
        falas.append(os.path.join(pasta, achou[0]) if achou else None)
    if all(falas):
        return falas
    if len(arquivos) == 1:
        print(f"Um arquivo só ({arquivos[0]}): dividindo nas pausas.")
        return dividir_em_falas(os.path.join(pasta, arquivos[0]), n, work)
    sys.exit(f"Em {pasta}: coloque fala01..fala{n:02d} (wav/mp3) ou um único áudio com as {n} falas em sequência.")


def main():
    falas_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KIT, r"audio\narracao-v2-capcut")
    nome = sys.argv[2] if len(sys.argv) > 2 else "FASTFOOD_v2_9x16.mp4"
    work = tempfile.mkdtemp(prefix="fastfood_v2_")
    shutil.copy(os.path.join(FONTS, "LuckiestGuy-Regular.ttf"), os.path.join(work, "title.ttf"))
    shutil.copy(os.path.join(FONTS, "LilitaOne-Regular.ttf"), os.path.join(work, "caption.ttf"))
    shutil.copy(os.path.join(KIT, r"audio\sfx\whoosh.wav"), os.path.join(work, "whoosh.wav"))
    falas = achar_falas(falas_dir, len(TOMADAS), work)
    for i, (ini, fim, titulo, legenda) in enumerate(TOMADAS, 1):
        fim = max(fim, ini + duracao(falas[i - 1]) + 0.45)   # a fala nunca é cortada
        print(f"tomada {i}/{len(TOMADAS)}: {titulo} ({fim - ini:.1f} s)")
        tomada(i, ini, fim, titulo, legenda, falas[i - 1], work)
    with open(os.path.join(work, "lista.txt"), "w") as f:
        f.writelines(f"file 'seg{i}.mp4'\n" for i in range(1, len(TOMADAS) + 1))
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, nome)
    run(["-f", "concat", "-safe", "0", "-i", "lista.txt", "-c:v", "copy",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", out], work)
    shutil.rmtree(work, ignore_errors=True)
    print("pronto:", out)


if __name__ == "__main__":
    main()
