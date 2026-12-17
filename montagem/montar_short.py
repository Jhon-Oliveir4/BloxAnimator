"""Monta o vídeo final de um episódio: imagem da tomada + efeitos de tela + texto + todo o som, e confere tudo.

Uso:  python montagem/montar_short.py saida/EP001/EP001.json --tomada tomada.mp4 [--conferido tomada.json]
                                                                [--registro saida_do_studio.txt]

Entra:
- o episódio compilado (compilar_episodio.py);
- a tomada gravada pelo OBS e o resultado do conferir_gravacao.py (recorte e quadro da claquete);
- o registro da Saída do Studio (linhas BLOX|...), quando houver: o som segue o tempo real de cada evento (trava 4).
Sai, em saida/<EP>/:
- <EP>_final.mp4 (vídeo longo), <EP>_curto.mp4 (corte curto, se o roteiro marcar), folha.jpg (1 quadro por segundo),
  relatorio.json (as conferências da seção 6.2 do guia 08).

Padrão visual: montagem/estilo.json. Precisa do FFmpeg; o resto é a biblioteca padrão do Python.
"""
from __future__ import annotations

import argparse
import array
import json
import math
import os
import re
import struct
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import conferir_gravacao as cg  # noqa: E402

TAXA = 48000


def ler_json(caminho: str) -> dict:
    with open(caminho, encoding="utf8") as f:
        return json.load(f)


# =====================================================================================================================
# Registro da tomada (trava 4)
# =====================================================================================================================
def ler_registro(texto: str, episodio: str) -> dict:
    """Lê as linhas BLOX|<EP>|<id>|<tipo>|<t> da Saída do Studio."""
    reais: dict[int, float] = {}
    trancos: list[float] = []
    fim = None
    for linha in texto.splitlines():
        i = linha.find("BLOX|")
        if i < 0:
            continue
        partes = linha[i:].strip().split("|")
        if len(partes) < 5 or partes[1] != episodio:
            continue
        if partes[2].isdigit():
            reais[int(partes[2])] = float(partes[4])
        elif partes[2] == "TRANCO":
            trancos.append(float(partes[3]))
        elif partes[2] == "FIM":
            fim = float(partes[4])
    return {"reais": reais, "trancos": trancos, "fim": fim}


def aplicar_tempos_reais(comp: dict, reais: dict[int, float]) -> dict:
    """Move cada som/legenda/efeito preso a um evento do Studio pela diferença entre o tempo real e o planejado."""
    plano = {e["id"]: e["t"] for e in comp["estudio"]}
    desvios = {i: reais[i] - plano[i] for i in reais if i in plano}
    m = comp["montagem"]
    for lista in (m["sons"], m["legendas"], m.get("tela", []), m.get("textos", [])):
        for item in lista:
            d = desvios.get(item.get("ref"))
            if d:
                item["t"] = round(item["t"] + d, 4)
                if "fim" in item:
                    item["fim"] = round(item["fim"] + d, 4)
    maior = max((abs(d) for d in desvios.values()), default=0.0)
    return {"eventos_com_tempo_real": len(desvios), "maior_desvio_s": round(maior, 4)}


# =====================================================================================================================
# Texto na tela (ASS: título, falas, onomatopeias)
# =====================================================================================================================
def cor_ass(hexrgb: str, alfa: int = 0) -> str:
    r, g, b = hexrgb[0:2], hexrgb[2:4], hexrgb[4:6]
    return f"&H{alfa:02X}{b}{g}{r}".upper()


def tempo_ass(t: float) -> str:
    t = max(0.0, t)
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def limpar_ass(texto: str) -> str:
    return texto.replace("\\", "/").replace("{", "(").replace("}", ")").replace("\n", " ")


def quebrar(texto: str, largura: int) -> list[str]:
    linhas, atual = [], ""
    for p in texto.split():
        if atual and len(atual) + 1 + len(p) > largura:
            linhas.append(atual)
            atual = p
        else:
            atual = (atual + " " + p).strip()
    return linhas + ([atual] if atual else [])


def gerar_ass(comp: dict, estilo: dict) -> str:
    fmt, ti, fa, tx = estilo["formato"], estilo["titulo"], estilo["fala"], estilo["texto"]
    fonte = estilo["fonte"]
    dur = comp["duracao"]
    linhas = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {fmt['largura']}", f"PlayResY: {fmt['altura']}",
        "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
        "MarginV, Encoding",
        f"Style: Titulo,{fonte},{ti['tamanho']},{cor_ass(ti['cor'])},&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,"
        f"{ti['contorno']},{ti['sombra']},8,60,60,0,1",
        f"Style: Fala,{fonte},{fa['tamanho']},{cor_ass(fa['cor'])},&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,"
        f"{fa['contorno']},{fa['sombra']},2,60,60,0,1",
        f"Style: Texto,{fonte},{tx['tamanho']},{cor_ass(tx['cor'])},&H000000FF,{cor_ass(tx['borda'])},{cor_ass(tx['borda'])},-1,0,0,0,100,100,0,0,1,"
        f"{tx['contorno']},{tx['sombra']},5,60,60,0,1",
    ]
    mc = estilo.get("marca")
    if mc and mc.get("texto"):
        linhas.append(f"Style: Marca,{mc['fonte']},{mc['tamanho']},{cor_ass(mc['cor'])},&H000000FF,&H00000000,&H00000000,"
                      f"0,0,0,0,100,100,2,0,1,{mc['contorno']},0,7,0,0,0,1")
    linhas += ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    if mc and mc.get("texto"):
        # marca d'água do canal: o vídeo todo, quase transparente, num canto sem rosto nem botões da plataforma
        alfa = f"&H{round((1 - mc['opacidade']) * 255):02X}&"
        linhas.append(f"Dialogue: 0,{tempo_ass(0)},{tempo_ass(dur)},Marca,,0,0,0,,"
                      f"{{\\an7\\pos({mc['x']},{mc['y']})\\frz{mc['giro']}\\alpha{alfa}}}{limpar_ass(mc['texto'])}")
    meio = fmt["largura"] // 2
    titulo = comp.get("titulo") or {}
    if titulo.get("texto"):
        pop_ms = int(ti["pop_quadros"] / fmt["fps"] * 1000)
        partes = []
        for linha in quebrar(titulo["texto"], titulo.get("max_chars_linha", ti["max_chars_linha"])):
            palavras = []
            for p in linha.split():
                limpa = limpar_ass(p)
                if titulo.get("destaque") and re.sub(r"\W", "", p).lower() == re.sub(r"\W", "", titulo["destaque"]).lower():
                    palavras.append(f"{{\\c{cor_ass(ti['destaque'])}}}{limpa}{{\\c{cor_ass(ti['cor'])}}}")
                else:
                    palavras.append(limpa)
            partes.append(" ".join(palavras))
        efeito = f"{{\\an8\\pos({meio},{titulo.get('y', ti['y'])})\\fs{titulo.get('tamanho', ti['tamanho'])}\\fscx60\\fscy60\\t(0,{pop_ms},\\fscx100\\fscy100)}}"
        linhas.append(f"Dialogue: 2,{tempo_ass(0)},{tempo_ass(dur)},Titulo,,0,0,0,,{efeito}" + "\\N".join(partes))
    # o dono pediu sem legenda das falas (14/12/2026); "legenda": true no estilo.json liga de novo
    for lg in (comp["montagem"]["legendas"] if fa.get("legenda", True) else []):
        texto = "\\N".join(limpar_ass(x) for x in lg["linhas"])
        efeito = f"{{\\an2\\pos({meio},{fa['y_base']})\\fscx85\\fscy85\\t(0,67,\\fscx100\\fscy100)}}"
        linhas.append(f"Dialogue: 1,{tempo_ass(lg['t'])},{tempo_ass(min(lg['fim'], dur))},Fala,,0,0,0,,{efeito}{texto}")
    for t in comp["montagem"]["textos"]:
        efeito = (f"{{\\an5\\pos({meio},{tx['y']})\\frz{tx['giro']}\\fscx40\\fscy40"
                  f"\\t(0,80,\\fscx118\\fscy118)\\t(80,160,\\fscx100\\fscy100)}}")
        linhas.append(f"Dialogue: 3,{tempo_ass(t['t'])},{tempo_ass(min(t['t'] + t['dur'], dur))},Texto,,0,0,0,,{efeito}"
                      f"{limpar_ass(t['texto'])}")
    return "\n".join(linhas) + "\n"


# =====================================================================================================================
# Imagem: recorte e efeitos de tela
# =====================================================================================================================
def expr_zoom(zooms: list[float], estilo: dict) -> str:
    z = estilo["efeitos"]["zoom_soco"]
    fps = estilo["formato"]["fps"]
    ida, volta, s = z["ida"] / fps, z["volta"] / fps, z["escala"] - 1
    termos = []
    for a in zooms:
        termos.append(f"if(between(t,{a:.4f},{a + ida:.4f}),(t-{a:.4f})/{ida:.4f},"
                      f"if(between(t,{a + ida:.4f},{a + ida + volta:.4f}),1-(t-{a + ida:.4f})/{volta:.4f},0))*{s:.4f}")
    return "1+" + "+".join(termos) if termos else "1"


def filtro_video(comp: dict, conferido: dict, estilo: dict, overlays: dict[str, int]) -> str:
    """Grafo do FFmpeg: [0:v] tomada -> [v] final. overlays: efeito -> índice da entrada (imagem PNG em loop)."""
    fmt, ef = estilo["formato"], estilo["efeitos"]
    fps = fmt["fps"]
    q0 = conferido["quadro_zero"] + round(comp["preRolo"] * fps)
    n = round(comp["duracao"] * fps)
    cadeia = [f"trim=start_frame={q0}:end_frame={q0 + n}", "setpts=PTS-STARTPTS", f"fps={fps}",
              conferido["ffmpeg_recorte"].replace(f"scale={cg.ALVO_L}:{cg.ALVO_A}", f"scale={fmt['largura']}:{fmt['altura']}")]
    tela = comp["montagem"]["tela"]
    zooms = [e["t"] for e in tela if e["efeito"] == "zoom_soco"]
    if zooms:
        z = expr_zoom(zooms, estilo)
        cadeia.append(f"scale=w='trunc(iw*({z})/2)*2':h='trunc(ih*({z})/2)*2':eval=frame:flags=bicubic")
        cadeia.append(f"crop={fmt['largura']}:{fmt['altura']}")
    for e in tela:
        a = e["t"]
        if e["efeito"] == "impacto":
            cadeia.append(f"eq=contrast={ef['impacto_contraste']}:saturation={ef['impacto_saturacao']}"
                          f":enable='between(t,{a:.4f},{a + e['dur'] - 0.001:.4f})'")
        elif e["efeito"] == "clarao":
            meio = e["dur"] / 2
            cor = ef["clarao_cor"]
            cadeia.append(f"drawbox=x=0:y=0:w=iw:h=ih:t=fill:color=0x{cor}@0.9:enable='between(t,{a:.4f},{a + meio:.4f})'")
            cadeia.append(f"drawbox=x=0:y=0:w=iw:h=ih:t=fill:color=0x{cor}@0.4"
                          f":enable='between(t,{a + meio + 0.0001:.4f},{a + e['dur']:.4f})'")
    grafo = [f"[0:v]{','.join(cadeia)}[b0]"]
    atual = "b0"
    k = 0
    for e in tela:
        if e["efeito"] not in ("linhas", "raios"):
            continue
        idx = overlays[e["efeito"]]
        opac = ef["linhas_opacidade"] if e["efeito"] == "linhas" else ef["raios_opacidade"]
        entrada = ef["linhas_entrada"] / fps
        k += 1
        grafo.append(f"[{idx}:v]fps={fps},format=rgba,colorchannelmixer=aa={opac},"
                     f"fade=in:st={e['t']:.4f}:d={entrada:.4f}:alpha=1,trim=duration={comp['duracao']:.4f}[o{k}]")
        grafo.append(f"[{atual}][o{k}]overlay=0:0:enable='between(t,{e['t']:.4f},{e['t'] + e['dur']:.4f})'[b{k}]")
        atual = f"b{k}"
    grafo.append(f"[{atual}]{estilo['nitidez']},ass=legendas.ass,format=yuv420p[v]")
    return ";".join(grafo)


def gerar_overlays(pasta: str, estilo: dict) -> dict[str, str]:
    """Linhas de velocidade e raios: sequências de imagens transparentes 1080x1920 (cache), uma por desenho.

    Linhas paradas parecem um adesivo na tela: como no anime, cada desenho tem linhas em outros ângulos e começando
    a outra distância do centro, e a montagem troca de desenho várias vezes por segundo (efeitos.linhas_troca_fps).
    Os raios giram devagar: cada desenho é o anterior girado, e o último emenda no primeiro.
    Devolve efeito -> padrão de arquivo com %d (desenhos 0..n-1)."""
    import random
    w, h = estilo["formato"]["largura"], estilo["formato"]["altura"]
    n = estilo["efeitos"].get("linhas_desenhos", 6)
    ang = "atan2(Y-H/2,X-W/2)"
    raio = "hypot(X-W/2,Y-H/2)"
    sorte = random.Random(7)
    defs = {"linhas": [], "raios": []}
    for i in range(n):
        p1, p2, p3, p4 = (round(sorte.uniform(0, 6.283), 3) for _ in range(4))
        borda = f"(430+120*sin({ang}*11+{p3})+70*sin({ang}*29+{p4}))"
        defs["linhas"].append(("255", "255", "255",
                               f"255*gt(sin({ang}*90+{p1}+3*sin({ang}*37+{p2})),0.93)*gt({raio},{borda})"
                               f"*min(1,({raio}-{borda})/240)"))
        giro = round(6.2832 * i / n, 4)
        defs["raios"].append(("255", "236", "150", f"255*gt(sin({ang}*22+{giro}),0.25)*min(1,{raio}/700)"))
    saida = {}
    os.makedirs(pasta, exist_ok=True)
    for nome, desenhos in defs.items():
        padrao = os.path.join(pasta, f"{nome}_mov{n}_%d.png")
        for i, (r, g, b, a) in enumerate(desenhos):
            caminho = padrao % i
            if os.path.exists(caminho):
                continue
            res = cg.rodar([cg.FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black@0:s={w}x{h}:d=1",
                            "-vf", f"format=rgba,geq=r={r}:g={g}:b={b}:a='{a}'", "-frames:v", "1", caminho])
            if res.returncode != 0:
                raise SystemExit("Não consegui gerar " + caminho + ": " + res.stderr.decode(errors="replace"))
        saida[nome] = padrao
    return saida


# =====================================================================================================================
# Som: mixagem na amostra exata (travas 6 e 7)
# =====================================================================================================================
def decodificar(arquivo: str, cache: str) -> array.array:
    """Arquivo de som -> estéreo intercalado float32 a 48 kHz (com cache)."""
    if not cg.tem_ffmpeg():
        dados = cg.ler_wav(arquivo, canais=2, taxa=TAXA)
        if dados is not None:
            return dados
    os.makedirs(cache, exist_ok=True)
    chave = re.sub(r"[^A-Za-z0-9_.-]", "_", os.path.abspath(arquivo))[-150:] + ".f32"
    destino = os.path.join(cache, chave)
    if not os.path.exists(destino) or os.path.getmtime(destino) < os.path.getmtime(arquivo):
        r = cg.rodar([cg.FFMPEG, "-v", "error", "-y", "-i", arquivo, "-ac", "2", "-ar", str(TAXA), "-f", "f32le", destino])
        if r.returncode != 0:
            raise SystemExit(f"Não consegui ler o som {arquivo}: " + r.stderr.decode(errors="replace"))
    dados = array.array("f")
    with open(destino, "rb") as f:
        dados.frombytes(f.read())
    return dados


def db(x: float) -> float:
    return 10 ** (x / 20)


def intervalos_de_voz(sons: list[dict], amostras_por: dict[str, int]) -> list[tuple[float, float]]:
    saida = []
    for s in sons:
        if s["camada"] == "voz" and s.get("arquivo"):
            saida.append((s["t"], s["t"] + amostras_por.get(s["arquivo"], 0) / TAXA))
    return saida


def envelope(t: float, intervalos: list[tuple[float, float]], rampa: float) -> float:
    """1 dentro de algum intervalo (com rampas suaves de 'rampa' s), 0 fora."""
    melhor = 0.0
    for a, b in intervalos:
        if a - rampa <= t <= b + rampa:
            if t < a:
                v = 1 - (a - t) / rampa
            elif t > b:
                v = 1 - (t - b) / rampa
            else:
                v = 1.0
            melhor = max(melhor, v)
    return melhor


def mixar(comp: dict, estilo: dict, cache: str) -> tuple[array.array, list[str]]:
    dur = comp["duracao"]
    n = int(round(dur * TAXA))
    mix = array.array("f", bytes(8 * n))  # estéreo intercalado
    picos = estilo["camadas_pico_db"]
    avisos = []
    sons = [s for s in comp["montagem"]["sons"] if s.get("arquivo")]
    dados = {}
    for s in sons:
        if s["arquivo"] not in dados:
            dados[s["arquivo"]] = decodificar(s["arquivo"], cache)
    amostras_por = {k: len(v) // 2 for k, v in dados.items()}
    voz = intervalos_de_voz(sons, amostras_por)
    silencios = [(x["t"], x["t"] + x["dur"]) for x in comp["montagem"]["silencios"]]
    abaixa = db(estilo["musica_abaixa_db_na_fala"])
    passo_env = 240  # recalcula os envelopes a cada 5 ms (rápido e sem degrau audível)
    for s in sons:
        x = dados[s["arquivo"]]
        tam = len(x) // 2
        if tam == 0:
            continue
        ganho = db(picos.get(s["camada"], -12) - s.get("pico_db", 0.0) + s.get("vol", 0))
        pan = max(-1.0, min(1.0, s.get("pan", 0.0)))
        gl, gr = ganho * min(1.0, 1 - pan), ganho * min(1.0, 1 + pan)
        inicio = int(round((s["t"] - s.get("ataque", 0.0)) * TAXA))  # o ataque cai no tempo do evento (trava 6)
        continuo = s["camada"] in ("ambiente", "musica")
        fim = int(round(min(s.get("ate", dur), dur) * TAXA)) if continuo else min(n, inicio + tam)
        entra = int(estilo["ambiente_entra_s"] * TAXA) if s["camada"] == "ambiente" else int(0.03 * TAXA)
        sai = int(estilo["ambiente_sai_s"] * TAXA) if s["camada"] == "ambiente" else int(0.03 * TAXA)
        eco = int(0.038 * TAXA) if s["camada"] == "voz" else 0
        g_env = 1.0
        for k in range(max(0, inicio), min(n, fim)):
            rel = k - inicio
            if continuo:
                j = rel % tam
                if (k - max(0, inicio)) % passo_env == 0:
                    t = k / TAXA
                    g_env = 1.0
                    g_env *= min(1.0, (rel + 1) / max(1, entra), (fim - k) / max(1, sai))
                    if s["camada"] == "musica":
                        g_env *= 1 - (1 - abaixa) * envelope(t, voz, 0.06)
                    g_env *= 1 - envelope(t, silencios, 0.02)
            else:
                j = rel
                if j >= tam:
                    break
                g_env = 1.0
            a, b = x[2 * j], x[2 * j + 1]
            if eco and rel >= eco:
                a += 0.12 * x[2 * (rel - eco)]
                b += 0.12 * x[2 * (rel - eco) + 1]
            mix[2 * k] += a * gl * g_env
            mix[2 * k + 1] += b * gr * g_env
        if inicio < 0:
            avisos.append(f"o som {s['som']} começaria antes do zero; entrou cortado")
    return mix, avisos


def salvar_wav_float(caminho: str, mix: array.array) -> None:
    dados = mix.tobytes()
    with open(caminho, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", 36 + len(dados)) + b"WAVE")
        f.write(b"fmt " + struct.pack("<IHHIIHH", 16, 3, 2, TAXA, TAXA * 8, 8, 32))
        f.write(b"data" + struct.pack("<I", len(dados)) + dados)


def medir_volume(wav: str, estilo: dict) -> dict:
    f = estilo["formato"]
    r = cg.rodar([cg.FFMPEG, "-hide_banner", "-nostats", "-i", wav, "-af",
                  f"loudnorm=I={f['lufs']}:TP={f['pico_dbtp']}:LRA={f['lra']}:print_format=json", "-f", "null", "-"])
    texto = r.stderr.decode(errors="replace")
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", texto, re.S)
    if not m:
        raise SystemExit("Não consegui medir o volume da mixagem:\n" + texto[-800:])
    return json.loads(m.group())


def filtro_loudnorm(medida: dict, estilo: dict) -> str:
    f = estilo["formato"]
    return (f"loudnorm=I={f['lufs']}:TP={f['pico_dbtp']}:LRA={f['lra']}:measured_I={medida['input_i']}"
            f":measured_TP={medida['input_tp']}:measured_LRA={medida['input_lra']}"
            f":measured_thresh={medida['input_thresh']}:offset={medida['target_offset']}:linear=true,aresample={TAXA}")


# =====================================================================================================================
# Conferências depois de montar (docs/08, seção 6.2)
# =====================================================================================================================
def sondar_final(arquivo: str) -> dict:
    r = cg.rodar([cg.FFPROBE, "-v", "error", "-show_entries",
                  "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,duration,color_space:format=duration",
                  "-of", "json", arquivo])
    return json.loads(r.stdout or b"{}")


def conferir_final(final: str, comp: dict, estilo: dict, pasta: str) -> dict:
    fmt, regras = estilo["formato"], estilo["regras"]
    rel: dict = {"problemas": [], "medidas": {}}
    p = rel["problemas"]
    info = sondar_final(final)
    v = next((s for s in info.get("streams", []) if s["codec_type"] == "video"), {})
    a = next((s for s in info.get("streams", []) if s["codec_type"] == "audio"), {})
    rel["medidas"]["formato"] = {"video": v, "audio": a}
    if (v.get("width"), v.get("height")) != (fmt["largura"], fmt["altura"]):
        p.append(f"tamanho {v.get('width')}x{v.get('height')} (o padrão é {fmt['largura']}x{fmt['altura']})")
    if abs(cg.fps_de(v.get("r_frame_rate", "0")) - fmt["fps"]) > 0.01:
        p.append(f"quadros por segundo {v.get('r_frame_rate')} (o padrão é {fmt['fps']})")
    if str(a.get("sample_rate")) != str(fmt["audio_hz"]):
        p.append(f"som a {a.get('sample_rate')} Hz (o padrão é {fmt['audio_hz']})")
    dv, da = float(v.get("duration", 0)), float(a.get("duration", 0))
    rel["medidas"]["duracoes"] = {"video": dv, "som": da, "roteiro": comp["duracao"]}
    if abs(dv - da) > 1 / fmt["fps"] + 1e-3:
        p.append(f"imagem ({dv:.3f} s) e som ({da:.3f} s) diferem mais de 1 quadro")

    r = cg.rodar([cg.FFMPEG, "-hide_banner", "-nostats", "-i", final, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"])
    txt = r.stderr.decode(errors="replace")
    resumo = txt[txt.rfind("Summary:"):] if "Summary:" in txt else ""
    mi = re.search(r"I:\s+(-?[\d.]+) LUFS", resumo)
    mp = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS", resumo)
    lufs = float(mi.group(1)) if mi else None
    pico = float(mp.group(1)) if mp and mp.group(1) != "-inf" else None
    rel["medidas"]["volume"] = {"lufs": lufs, "pico_dbtp": pico}
    if lufs is None or not (fmt["lufs"] - 1 <= lufs <= fmt["lufs"] + 1):
        p.append(f"volume {lufs} LUFS (o padrão é de {fmt['lufs'] - 1} a {fmt['lufs'] + 1})")
    if pico is not None and pico > fmt["pico_dbtp"] + 0.3:
        p.append(f"pico real {pico} dBTP (máximo {fmt['pico_dbtp']})")

    brilhos = brilho_por_quadro(final)
    claroes = picos_de_brilho(brilhos, fmt["fps"])
    rel["medidas"]["claroes"] = len(claroes)
    for t in claroes:
        if sum(1 for x in claroes if t <= x < t + 1) > regras["claroes_por_segundo"] and not comp.get("teste"):
            p.append(f"mais de {regras['claroes_por_segundo']} clarões em 1 s a partir de {t:.2f} s")
            break

    if not comp.get("teste"):
        r = cg.rodar([cg.FFMPEG, "-hide_banner", "-nostats", "-i", final, "-an", "-vf",
                      "scale=270:-2,scdet=threshold=12,metadata=print:file=-", "-f", "null", "-"])
        cortes = len(re.findall(r"lavfi\.scd\.time=", r.stdout.decode(errors="replace")))
        media = comp["duracao"] / (cortes + 1)
        rel["medidas"]["ritmo"] = {"cortes": cortes, "plano_medio_s": round(media, 2)}
        if not (regras["ritmo_min_s"] <= media <= regras["ritmo_max_s"]):
            p.append(f"plano médio de {media:.2f} s (as referências: de {regras['ritmo_min_s']} a {regras['ritmo_max_s']} s)")
        r = cg.rodar([cg.FFMPEG, "-hide_banner", "-nostats", "-i", final, "-vn", "-af", "silencedetect=noise=-50dB:d=0.6",
                      "-f", "null", "-"])
        txt = r.stderr.decode(errors="replace")
        ini = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", txt)]
        fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", txt)] + [comp["duracao"]]
        marcados = [(s["t"] - 0.1, s["t"] + s["dur"] + 0.1) for s in comp["montagem"]["silencios"]]
        for a0, b0 in zip(ini, fim):
            if not any(x <= a0 and b0 <= y for x, y in marcados):
                p.append(f"silêncio sem querer de {max(a0, 0):.2f} a {b0:.2f} s")

    if comp.get("teste") and comp["episodio"] == "EP000":
        rel["medidas"]["sincronia"] = medir_sincronia(final, claroes, comp, fmt["fps"])
        if rel["medidas"]["sincronia"]["pior_ms"] is None or rel["medidas"]["sincronia"]["pior_ms"] > 1000 / fmt["fps"]:
            p.append(f"teste de sincronia: pior diferença clarão x bipe de {rel['medidas']['sincronia']['pior_ms']} ms "
                     f"(máximo {1000 / fmt['fps']:.1f} ms)")

    folha = os.path.join(pasta, "folha.jpg")
    linhas = max(1, math.ceil(comp["duracao"] / 6))
    cg.rodar([cg.FFMPEG, "-v", "error", "-y", "-i", final, "-vf", f"fps=1,scale=216:384,tile=6x{linhas}",
              "-frames:v", "1", folha])
    rel["folha"] = folha
    return rel


def brilho_por_quadro(arquivo: str) -> list[float]:
    r = cg.rodar([cg.FFMPEG, "-hide_banner", "-nostats", "-i", arquivo, "-an", "-vf",
                  "scale=270:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"])
    return cg.ler_difs(r.stdout.decode(errors="replace"))


def picos_de_brilho(brilhos: list[float], fps: float, salto: float = 60.0) -> list[float]:
    """Instantes em que o brilho médio sobe de uma vez (clarão)."""
    return [round(i / fps, 4) for i in range(1, len(brilhos)) if brilhos[i] - brilhos[i - 1] >= salto]


def inicios_de_bipe(arquivo: str, limiar: float = 0.25) -> list[float]:
    r = cg.rodar([cg.FFMPEG, "-v", "error", "-i", arquivo, "-vn", "-ac", "1", "-ar", str(TAXA), "-f", "f32le", "-"])
    x = array.array("f")
    x.frombytes(r.stdout[: len(r.stdout) // 4 * 4])
    inicios, quieto = [], TAXA
    for i, v in enumerate(x):
        if abs(v) >= limiar:
            if quieto >= int(0.2 * TAXA):
                inicios.append(round(i / TAXA, 4))
            quieto = 0
        else:
            quieto += 1
    return inicios


def medir_sincronia(final: str, claroes: list[float], comp: dict, fps: float) -> dict:
    bipes_t = inicios_de_bipe(final)
    difs = []
    for c in claroes:
        if bipes_t:
            b = min(bipes_t, key=lambda x: abs(x - c))
            difs.append(round((b - c) * 1000, 1))
    pior = max((abs(d) for d in difs), default=None)
    return {"claroes": len(claroes), "bipes": len(bipes_t), "diferencas_ms": difs, "pior_ms": pior}


# =====================================================================================================================
# Principal
# =====================================================================================================================
def conferir_claquete_fim(tomada: str, conferido: dict, comp: dict, fps: float) -> dict:
    """A claquete de fim deve aparecer exatamente 'duração' depois do zero (trava 2)."""
    esperado = conferido["quadro_zero"] + round((comp["preRolo"] + comp["duracao"]) * fps)
    inicio = max(0, esperado - 30) / fps
    lw, la = conferido["largura"] // cg.REDUCAO, conferido["altura"] // cg.REDUCAO
    r = cg.rodar([cg.FFMPEG, "-v", "error", "-ss", f"{inicio:.4f}", "-t", "1.2", "-i", tomada, "-an",
                  "-vf", f"scale={lw}:{la},format=gray", "-f", "rawvideo", "-"])
    tam = lw * la
    for k in range(len(r.stdout) // tam):
        if cg.fracao_branca(r.stdout[k * tam:(k + 1) * tam]) >= cg.CLAQUETE_MIN:
            achado = max(0, esperado - 30) + k
            return {"esperado": esperado, "achado": achado, "diferenca_quadros": achado - esperado}
    return {"esperado": esperado, "achado": None, "diferenca_quadros": None}


def montar(comp_path: str, tomada: str, conferido_path: str | None, registro_path: str | None) -> dict:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    comp = ler_json(comp_path)
    estilo = ler_json(os.path.join(AQUI, "estilo.json"))
    pasta = os.path.dirname(os.path.abspath(comp_path))
    ep = comp["episodio"]
    fmt = estilo["formato"]
    if comp.get("erros"):
        raise SystemExit("O episódio compilado tem erros de roteiro; compile de novo depois de corrigir.")

    conferido = ler_json(conferido_path) if conferido_path else None
    if conferido is None:
        print("Conferindo a gravação...")
        conferido_path = os.path.join(pasta, "tomada.json")
        r = subprocess.run([sys.executable, "-I", os.path.join(AQUI, "conferir_gravacao.py"), tomada, "--json", conferido_path])
        conferido = ler_json(conferido_path)
        if r.returncode != 0:
            raise SystemExit("A gravação não passou na conferência (veja acima): grave de novo.")
    relatorio: dict = {"episodio": ep, "tomada": os.path.abspath(tomada)}

    fim = conferir_claquete_fim(tomada, conferido, comp, fmt["fps"])
    relatorio["claquete_fim"] = fim
    if fim["diferenca_quadros"] is None:
        print("Aviso: claquete de fim não encontrada (a tomada parou antes do fim?).")
    elif abs(fim["diferenca_quadros"]) > 2:
        raise SystemExit(f"A tomada esticou {fim['diferenca_quadros']} quadros entre as claquetes: grave de novo.")

    if registro_path:
        with open(registro_path, encoding="utf8", errors="replace") as f:
            reg = ler_registro(f.read(), ep)
        relatorio["tempo_real"] = aplicar_tempos_reais(comp, reg["reais"])
        relatorio["trancos_no_studio"] = reg["trancos"]
    else:
        relatorio["tempo_real"] = "sem registro: usei os tempos planejados"

    with open(os.path.join(pasta, "legendas.ass"), "w", encoding="utf8", newline="\n") as f:
        f.write(gerar_ass(comp, estilo))

    print("Mixando o som...")
    cache = os.path.join(os.path.dirname(pasta), "_cache")
    mix, avisos = mixar(comp, estilo, os.path.join(cache, "sons"))
    relatorio["avisos_som"] = avisos
    wav = os.path.join(pasta, "mix.wav")
    salvar_wav_float(wav, mix)
    medida = medir_volume(wav, estilo)

    overlays = gerar_overlays(os.path.join(cache, "tela"), estilo)
    usados = sorted({e["efeito"] for e in comp["montagem"]["tela"] if e["efeito"] in overlays})
    entradas = ["-i", os.path.abspath(tomada), "-i", wav]
    indice = {}
    for nome in usados:
        indice[nome] = 2 + len(indice)
        troca = estilo["efeitos"].get("linhas_troca_fps", 15)
        entradas += ["-loop", "1", "-framerate", str(troca), "-start_number", "0", "-i", overlays[nome]]
    grafo = filtro_video(comp, conferido, estilo, indice) + f";[1:a]{filtro_loudnorm(medida, estilo)}[a]"
    final = os.path.join(pasta, f"{ep}_final.mp4")
    print("Montando a imagem...")
    cmd = [cg.FFMPEG, "-hide_banner", "-v", "error", "-y", *entradas, "-filter_complex", grafo,
           "-map", "[v]", "-map", "[a]", "-t", f"{comp['duracao']:.4f}", "-r", str(fmt["fps"]),
           "-c:v", "libx264", "-preset", fmt["preset"], "-crf", str(fmt["crf"]), "-pix_fmt", "yuv420p",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
           "-c:a", "aac", "-b:a", f"{fmt['audio_kbps']}k", "-ar", str(fmt["audio_hz"]), "-movflags", "+faststart", final]
    r = subprocess.run(cmd, cwd=pasta, capture_output=True)
    if r.returncode != 0:
        raise SystemExit("A montagem falhou:\n" + r.stderr.decode(errors="replace")[-2000:])

    if comp.get("corteCurto"):
        relatorio["curto"] = cortar_curto(final, comp, estilo, os.path.join(pasta, f"{ep}_curto.mp4"))

    print("Conferindo o vídeo final...")
    relatorio["conferencia"] = conferir_final(final, comp, estilo, pasta)
    relatorio["final"] = final
    with open(os.path.join(pasta, "relatorio.json"), "w", encoding="utf8", newline="\n") as f:
        json.dump(relatorio, f, ensure_ascii=False, indent=1)
    return relatorio


def cortar_curto(final: str, comp: dict, estilo: dict, destino: str) -> str:
    fmt = estilo["formato"]
    partes, rotulos = [], []
    for i, (a, b) in enumerate(comp["corteCurto"]):
        d = b - a
        partes.append(f"[0:v]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS[v{i}]")
        partes.append(f"[0:a]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS,"
                      f"afade=t=in:d=0.01,afade=t=out:st={max(0, d - 0.01):.4f}:d=0.01[a{i}]")
        rotulos.append(f"[v{i}][a{i}]")
    grafo = ";".join(partes) + ";" + "".join(rotulos) + f"concat=n={len(rotulos)}:v=1:a=1[v][a]"
    r = cg.rodar([cg.FFMPEG, "-hide_banner", "-v", "error", "-y", "-i", final, "-filter_complex", grafo,
                  "-map", "[v]", "-map", "[a]", "-r", str(fmt["fps"]), "-c:v", "libx264", "-preset", fmt["preset"],
                  "-crf", str(fmt["crf"]), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                  "-color_trc", "bt709", "-c:a", "aac", "-b:a", f"{fmt['audio_kbps']}k", "-ar", str(fmt["audio_hz"]),
                  "-movflags", "+faststart", destino])
    if r.returncode != 0:
        raise SystemExit("O corte curto falhou:\n" + r.stderr.decode(errors="replace")[-1500:])
    return destino


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("episodio", help="saida/<EP>/<EP>.json (compilado)")
    p.add_argument("--tomada", required=True, help="gravação do OBS")
    p.add_argument("--conferido", help="resultado do conferir_gravacao.py (se faltar, ele roda agora)")
    p.add_argument("--registro", help="texto da Saída do Studio com as linhas BLOX|")
    a = p.parse_args()
    rel = montar(a.episodio, a.tomada, a.conferido, a.registro)
    probs = rel["conferencia"]["problemas"]
    print(f"\nVídeo: {rel['final']}" + (f"\nCorte curto: {rel['curto']}" if rel.get("curto") else ""))
    print(f"Folha de miniaturas: {rel['conferencia']['folha']}")
    if probs:
        print("\nO VÍDEO NÃO PASSOU NAS CONFERÊNCIAS:")
        for x in probs:
            print(" -", x)
        sys.exit(1)
    print("Passou em todas as conferências. Assista no celular (alto-falante a 50 % e fone) antes de postar.")


if __name__ == "__main__":
    main()
