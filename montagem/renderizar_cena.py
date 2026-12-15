"""Renderização quadro a quadro, sem gravar a tela em tempo real (docs/08).

Uso:  python montagem/renderizar_cena.py --ep DEMO --tela X,Y,L,A [--fps 60]

--tela é o retângulo, em pixels reais, do monitor onde a janela do Studio está (de preferência a tela virtual em
2160x3840, para a área do jogo passar de 1080x1920). Precisa do numpy (o Python do Blender tem).

Fica ouvindo em http://127.0.0.1:8767 e conversa com o Studio:
  1. no Play, o studio/GravadorCena.luau manda a cena anotada  -> saida/<EP>/cena.json
  2. no modo edição, o studio/RenderizarCena.luau pede a cena (GET /dados), mostra a claquete branca e pede
     /calibrar (este script acha a área do jogo pelo branco); depois põe cada quadro e pede /quadro.
     Cada /quadro tira uma foto da área do jogo e manda para o FFmpeg -> saida/<EP>/<EP>_render.mp4 (60 q/s).
  3. /fim fecha o vídeo. O resultado entra no produzir.py como uma tomada qualquer (--tomada).
     Cada render completo guarda a cena usada em saida/<EP>/<EP>_render_cena.json.
  Render parcial (só o que mudou): montagem/emendar_render.py diz de qual quadro começar (o corte de câmera do
  plano mudado, nos dois ensaios); RenderizarCena.Comecar(60, quadro) fotografa só dali em diante, /calibrar?desde=
  grava em <EP>_render_parte.mp4 e o /fim emenda: quadros antigos até o corte + os novos -> <EP>_render.mp4
  (o anterior fica em <EP>_render_anterior.mp4).
Também serve os arquivos de studio/ em GET /arquivo/<nome>, para instalar scripts no Studio.
"""
from __future__ import annotations

import argparse
import ctypes
import ctypes.wintypes as wt
import json
import os
import shutil
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
PORTA = 8767

ctypes.windll.shcore.SetProcessDpiAwareness(2)
u32, g32 = ctypes.windll.user32, ctypes.windll.gdi32
u32.GetDC.restype = wt.HDC
u32.GetDC.argtypes = [wt.HWND]
u32.ReleaseDC.argtypes = [wt.HWND, wt.HDC]
g32.CreateCompatibleDC.restype = wt.HDC
g32.CreateCompatibleDC.argtypes = [wt.HDC]
g32.CreateCompatibleBitmap.restype = wt.HBITMAP
g32.CreateCompatibleBitmap.argtypes = [wt.HDC, ctypes.c_int, ctypes.c_int]
g32.SelectObject.restype = wt.HGDIOBJ
g32.SelectObject.argtypes = [wt.HDC, wt.HGDIOBJ]
g32.BitBlt.argtypes = [wt.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.HDC, ctypes.c_int,
                       ctypes.c_int, wt.DWORD]
g32.GetDIBits.argtypes = [wt.HDC, wt.HBITMAP, wt.UINT, wt.UINT, ctypes.c_void_p, ctypes.c_void_p, wt.UINT]
g32.DeleteObject.argtypes = [wt.HGDIOBJ]
g32.DeleteDC.argtypes = [wt.HDC]


u32.WindowFromPoint.restype = wt.HWND
u32.WindowFromPoint.argtypes = [wt.POINT]
u32.GetAncestor.restype = wt.HWND
u32.GetAncestor.argtypes = [wt.HWND, wt.UINT]
u32.GetWindowRect.argtypes = [wt.HWND, ctypes.POINTER(wt.RECT)]
u32.ShowWindow.argtypes = [wt.HWND, ctypes.c_int]
u32.IsZoomed.argtypes = [wt.HWND]


def janela_no_ponto(x: int, y: int) -> int:
    """Janela principal (raiz) que aparece no ponto (x, y) da tela."""
    h = u32.WindowFromPoint(wt.POINT(x, y))
    return u32.GetAncestor(h, 2) if h else 0  # GA_ROOT


def retangulo(hwnd: int) -> tuple[int, int, int, int]:
    r = wt.RECT()
    u32.GetWindowRect(hwnd, ctypes.byref(r))
    return r.left, r.top, r.right, r.bottom


def janela_ok() -> str:
    """Confere se a janela do Studio continua do mesmo tamanho e na frente da área do jogo. Se não, maximiza de novo
    e espera até 60 s. Sem isto, uma janela que mudou de tamanho entra no vídeo (o fundo da tela aparece)."""
    x, y, w, h = Estado.recorte
    pontos = [(x + w // 2, y + h // 2), (x + 5, y + 5), (x + w - 5, y + h - 5)]
    limite = time.time() + 60
    consertou = False
    while True:
        if retangulo(Estado.janela) == Estado.ret_janela and all(janela_no_ponto(*p) == Estado.janela for p in pontos):
            if consertou:
                time.sleep(1.5)  # a imagem do Studio se refaz depois de voltar ao tamanho
            return "ok" if not consertou else "ok (janela consertada)"
        if time.time() > limite:
            raise RuntimeError("a janela do Studio saiu do lugar e não voltou em 60 s")
        if not consertou:
            print("janela do Studio saiu do lugar: maximizando de novo", flush=True)
        consertou = True
        u32.ShowWindow(Estado.janela, 3)  # SW_MAXIMIZE
        time.sleep(0.5)


class BMI(ctypes.Structure):
    _fields_ = [("biSize", wt.DWORD), ("biWidth", wt.LONG), ("biHeight", wt.LONG), ("biPlanes", wt.WORD),
                ("biBitCount", wt.WORD), ("biCompression", wt.DWORD), ("biSizeImage", wt.DWORD),
                ("biXPelsPerMeter", wt.LONG), ("biYPelsPerMeter", wt.LONG), ("biClrUsed", wt.DWORD),
                ("biClrImportant", wt.DWORD)]


def foto(x: int, y: int, w: int, h: int) -> bytes:
    """Foto BGRA de um retângulo da área de trabalho (inclui a tela virtual)."""
    tela = u32.GetDC(None)
    dc = g32.CreateCompatibleDC(tela)
    bmp = g32.CreateCompatibleBitmap(tela, w, h)
    velho = g32.SelectObject(dc, bmp)
    g32.BitBlt(dc, 0, 0, w, h, tela, x, y, 0x00CC0020)
    bmi = BMI(40, w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
    buf = ctypes.create_string_buffer(w * h * 4)
    g32.GetDIBits(dc, bmp, 0, h, buf, ctypes.byref(bmi), 0)
    g32.SelectObject(dc, velho)
    g32.DeleteObject(bmp)
    g32.DeleteDC(dc)
    u32.ReleaseDC(None, tela)
    return buf.raw


def maior_trecho(marcas: np.ndarray) -> tuple[int, int]:
    melhor, ini, a = (0, 0), None, 0
    for i, m in enumerate(list(marcas) + [False]):
        if m and ini is None:
            ini = i
        elif not m and ini is not None:
            if i - ini > melhor[1] - melhor[0]:
                melhor = (ini, i)
            ini = None
    return melhor


def achar_area(img: np.ndarray) -> tuple[int, int, int, int]:
    """Retângulo branco da claquete (x, y, l, a) dentro da foto."""
    branco = (img[:, :, :3] >= 245).all(axis=2)
    y0, y1 = maior_trecho(branco.mean(axis=1) > 0.3)
    x0, x1 = maior_trecho(branco[y0:y1].mean(axis=0) > 0.9)
    return x0, y0, x1 - x0, y1 - y0


class Estado:
    tela = (0, 0, 0, 0)
    fps = 60
    ep = "DEMO"
    cab: dict | None = None
    partes: list = []
    recorte = None
    desde: int | None = None  # render parcial: quadro em que o trecho novo começa
    ffmpeg: subprocess.Popen | None = None
    quadros = 0
    inicio = 0.0
    anterior: bytes | None = None
    iguais = 0  # quadros que ficaram iguais ao anterior mesmo esperando (cena parada de verdade)
    janela = 0  # janela do Studio achada na calibração, e o retângulo dela
    ret_janela = (0, 0, 0, 0)
    consertos = 0  # vezes em que a janela saiu do lugar e foi maximizada de novo


def caminho_cena() -> str:
    return os.path.join(RAIZ, "saida", Estado.ep, "cena.json")


def caminho_video(sufixo: str = "") -> str:
    return os.path.join(RAIZ, "saida", Estado.ep, f"{Estado.ep}_render{sufixo}.mp4")


def emendar(desde: int) -> str:
    """Quadros 0..desde-1 do render anterior + o render parcial novo -> render completo."""
    inteiro, parte, anterior = caminho_video(), caminho_video("_parte"), caminho_video("_anterior")
    if os.path.exists(anterior):
        os.remove(anterior)
    os.replace(inteiro, anterior)
    ff = shutil.which("ffmpeg") or "ffmpeg"
    grafo = (f"[0:v]trim=end_frame={desde},setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];"
             f"[a][b]concat=n=2:v=1:a=0,format=yuv420p[v]")
    r = subprocess.run([ff, "-v", "error", "-y", "-i", anterior, "-i", parte, "-filter_complex", grafo, "-map", "[v]",
                        "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-r", str(Estado.fps), inteiro],
                       capture_output=True, text=True)
    if r.returncode != 0:
        os.replace(anterior, inteiro)
        raise RuntimeError("emenda falhou: " + r.stderr[-400:])
    return f"emendado a partir do quadro {desde}"


class Pedidos(BaseHTTPRequestHandler):
    def log_message(self, *a):  # silêncio: um pedido por quadro
        pass

    def responder(self, corpo: bytes | str, codigo: int = 200, tipo: str = "text/plain; charset=utf-8"):
        if isinstance(corpo, str):
            corpo = corpo.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/dados":
            with open(caminho_cena(), "rb") as f:
                return self.responder(f.read(), tipo="application/json")
        if u.path.startswith("/arquivo/"):
            nome = os.path.basename(u.path[len("/arquivo/"):])
            for pasta in (os.path.join(RAIZ, "studio"), os.path.join(RAIZ, "saida", Estado.ep)):
                arq = os.path.join(pasta, nome)
                if os.path.isfile(arq):
                    with open(arq, "rb") as f:
                        return self.responder(f.read())
        self.responder("não achei", 404)

    def do_POST(self):
        u = urlparse(self.path)
        corpo = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        try:
            self.responder(self.tratar(u.path, parse_qs(u.query), corpo))
        except Exception as erro:  # o Studio recebe o motivo
            print("ERRO", u.path, erro, flush=True)
            self.responder(f"erro: {erro}", 500)

    def tratar(self, rota: str, q: dict, corpo: bytes) -> str:
        if rota == "/dados/inicio":
            Estado.cab = json.loads(corpo)
            Estado.partes = []
            print(f"cena chegando: {len(Estado.cab['pecas'])} peças", flush=True)
            return "ok"
        if rota == "/dados/parte":
            Estado.partes.extend(json.loads(corpo))
            return "ok"
        if rota == "/dados/fim":
            cena = dict(Estado.cab or {}, amostras=Estado.partes)
            os.makedirs(os.path.dirname(caminho_cena()), exist_ok=True)
            with open(caminho_cena(), "w", encoding="utf-8") as f:
                json.dump(cena, f)
            dur = Estado.partes[-1][0] - Estado.partes[0][0] if Estado.partes else 0
            print(f"cena salva: {len(Estado.partes)} amostras, {dur:.2f} s -> {caminho_cena()}", flush=True)
            return "ok"
        if rota == "/calibrar":
            x, y, w, h = Estado.tela
            img = np.frombuffer(foto(x, y, w, h), np.uint8).reshape(h, w, 4)
            ax, ay, aw, ah = achar_area(img)
            if aw < 200 or ah < 200:
                return f"não achei a claquete branca na tela {Estado.tela} (área {aw}x{ah})"
            # recorte 9:16 no meio da área do jogo, com margem de 2 px (borda do viewport)
            ax, ay, aw, ah = ax + 2, ay + 2, aw - 4, ah - 4
            if aw * 16 > ah * 9:
                cw, ch = (ah * 9 // 16) // 2 * 2, ah // 2 * 2
            else:
                cw, ch = aw // 2 * 2, (aw * 16 // 9) // 2 * 2
            cx, cy = x + ax + (aw - cw) // 2, y + ay + (ah - ch) // 2
            Estado.recorte = (cx, cy, cw, ch)
            Estado.desde = int(q["desde"][0]) if q.get("desde") else None
            Estado.janela = janela_no_ponto(cx + cw // 2, cy + ch // 2)
            Estado.ret_janela = retangulo(Estado.janela)
            ff = shutil.which("ffmpeg") or "ffmpeg"
            Estado.ffmpeg = subprocess.Popen(
                [ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{cw}x{ch}", "-r", str(Estado.fps),
                 "-i", "-", "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "fast",
                 "-crf", "14", "-r", str(Estado.fps), caminho_video("_parte" if Estado.desde is not None else "")],
                stdin=subprocess.PIPE)
            Estado.quadros, Estado.inicio, Estado.anterior, Estado.iguais = 0, time.time(), None, 0
            aviso = "" if cw >= 1080 else f" (área menor que 1080x1920: ampliada, perde nitidez)"
            print(f"área do jogo {aw}x{ah}, recorte 9:16 {cw}x{ch} em ({cx},{cy}){aviso}", flush=True)
            return f"ok {cw}x{ch}{aviso}"
        if rota == "/estavel":
            # cena parada no Studio: se a imagem mudou desde a última foto, algo ainda está carregando (roupa sendo
            # remontada). Nuvens e luz andando mudam pouco; roupa trocando de cinza para colorida muda muito.
            if not Estado.recorte:
                return "erro: calibre antes"
            x, y, w, h = Estado.recorte
            img = np.frombuffer(foto(x, y, w, h), np.uint8).reshape(h, w, 4)[::4, ::4, :3].astype(np.int16)
            antes, Estado.ultima = getattr(Estado, "ultima", None), img
            if antes is None or antes.shape != img.shape:
                return "nao"
            d = np.abs(img - antes).mean(axis=2)
            bh, bw = d.shape[0] // 16 * 16, d.shape[1] // 16 * 16
            blocos = d[:bh, :bw].reshape(bh // 16, 16, bw // 16, 16).mean(axis=(1, 3))
            return "sim" if blocos.max() < 6 else f"nao {blocos.max():.1f}"
        if rota == "/quadro":
            if not Estado.ffmpeg:
                return "erro: calibre antes"
            # Fora de foco o Studio desenha a tela mais devagar do que calcula a cena: a foto só vale quando a imagem
            # já é outra (senão o vídeo teria quadro repetido). Cena parada de verdade (claquete) segue após 0,5 s.
            if "consertada" in janela_ok():
                Estado.consertos += 1
            limite = time.time() + 0.5
            while True:
                img = foto(*Estado.recorte)
                if Estado.anterior is None or img[::1009] != Estado.anterior[::1009] or time.time() > limite:
                    break
                time.sleep(0.008)
            if time.time() > limite:
                Estado.iguais += 1
            Estado.anterior = img
            Estado.ffmpeg.stdin.write(img)
            Estado.quadros += 1
            if Estado.quadros % 120 == 0:
                print(f"{Estado.quadros} quadros ({Estado.quadros / (time.time() - Estado.inicio):.1f} q/s)", flush=True)
            return "ok"
        if rota == "/fim":
            if Estado.ffmpeg:
                Estado.ffmpeg.stdin.close()
                Estado.ffmpeg.wait()
                Estado.ffmpeg = None
                print(f"vídeo pronto: {Estado.quadros} quadros ({Estado.iguais} iguais ao anterior, janela consertada {Estado.consertos} vez(es)) ->{caminho_video()}",
                      flush=True)
                if Estado.desde is not None:
                    nota = emendar(Estado.desde)
                    print(nota, flush=True)
                    Estado.desde = None
                    return f"{Estado.quadros} quadros novos, {nota}, em {caminho_video()}"
                shutil.copyfile(caminho_cena(), os.path.join(RAIZ, "saida", Estado.ep, f"{Estado.ep}_render_cena.json"))
                return f"{Estado.quadros} quadros em {caminho_video()}"
            return "nada a fechar"
        return "rota desconhecida"


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ep", required=True)
    p.add_argument("--tela", required=True, help="X,Y,L,A do monitor com o Studio")
    p.add_argument("--fps", type=int, default=60)
    a = p.parse_args()
    Estado.ep, Estado.fps = a.ep, a.fps
    Estado.tela = tuple(int(v) for v in a.tela.split(","))
    print(f"ouvindo em http://127.0.0.1:{PORTA} (episódio {a.ep}, tela {Estado.tela})", flush=True)
    HTTPServer(("127.0.0.1", PORTA), Pedidos).serve_forever()


if __name__ == "__main__":
    main()
