"""Leitura das planilhas exportadas pelas plataformas (YouTube Studio, TikTok Studio, Instagram/Meta).

Só biblioteca padrão. Lê CSV (vírgula, ponto e vírgula ou tabulação; UTF-8, UTF-16 ou Windows-1252) e XLSX (a primeira
planilha). Os cabeçalhos são reconhecidos pelos apelidos de metricas/colunas.json, em português e em inglês.

As planilhas ficam em metricas/entrada/<plataforma>/ (youtube, tiktok, instagram). Essa pasta não vai para o git.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import os
import re
import unicodedata
import zipfile
from xml.etree import ElementTree

AQUI = os.path.dirname(os.path.abspath(__file__))
PLATAFORMAS = ("youtube", "tiktok", "instagram")
INTEIROS = {"visualizacoes", "impressoes", "alcance", "curtidas", "comentarios", "compartilhamentos", "salvamentos",
            "seguidores", "visitas_perfil"}
PORCENTAGENS = {"ctr_pct", "ficou_pct", "retencao_pct", "conclusao_pct"}
SEGUNDOS = {"duracao_s", "tempo_medio_s"}
TEXTOS = {"video_id", "titulo", "texto_post", "link", "data"}


def normalizar(texto: str) -> str:
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"\(\s*%\s*\)|%", "", t)
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return t.strip()


def carregar_apelidos(caminho: str | None = None) -> dict[str, str]:
    with open(caminho or os.path.join(AQUI, "colunas.json"), encoding="utf8") as f:
        bruto = json.load(f)
    apelidos = {}
    for campo, nomes in bruto.items():
        if campo.startswith("_"):
            continue
        for nome in nomes:
            apelidos.setdefault(normalizar(nome), campo)
    return apelidos


# ---------------------------------------------------------------------------------------------------------------------
# Números
# ---------------------------------------------------------------------------------------------------------------------
def numero(valor, inteiro: bool = False) -> float | None:
    """'1.234' / '1,234' / '12,5%' / '1,2 mil' / '3.4K' / '—' -> número (ou None)."""
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    s = str(valor).strip().lower().replace(" ", " ").replace("%", "").strip()
    if s in ("", "-", "—", "–", "n/a", "na", "null"):
        return None
    mult = 1.0
    for suf, m in ((" mi", 1e6), ("mi", 1e6), ("m", 1e6), (" mil", 1e3), ("mil", 1e3), ("k", 1e3), ("b", 1e9)):
        if s.endswith(suf) and re.match(r"^[\d.,\s]+$", s[: -len(suf)].strip() or "x"):
            mult, s = m, s[: -len(suf)].strip()
            break
    s = s.replace(" ", "")
    if not re.match(r"^-?[\d.,]+$", s):
        return None
    if "," in s and "." in s:
        dec = "," if s.rfind(",") > s.rfind(".") else "."
        s = s.replace("." if dec == "," else ",", "").replace(",", ".")
    elif "," in s or "." in s:
        sep = "," if "," in s else "."
        partes = s.split(sep)
        milhar = len(partes) > 2 or (len(partes[-1]) == 3 and inteiro)
        s = s.replace(sep, "") if milhar else s.replace(sep, ".")
    try:
        return float(s) * mult
    except ValueError:
        return None


def segundos(valor) -> float | None:
    """'0:00:14' / '0:14' / '14' / '14s' / '14,5' -> segundos."""
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    s = str(valor).strip().lower().rstrip("s").strip()
    if ":" in s:
        try:
            partes = [float(p.replace(",", ".")) for p in s.split(":")]
        except ValueError:
            return None
        total = 0.0
        for p in partes:
            total = total * 60 + p
        return total
    return numero(s)


FORMATOS_DATA = ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d",
                 "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y", "%m/%d/%Y %H:%M", "%m/%d/%Y", "%b %d, %Y",
                 "%d %b %Y", "%B %d, %Y")


def data(valor) -> dt.datetime | None:
    if valor is None or str(valor).strip() == "":
        return None
    if isinstance(valor, (int, float)):  # número de série do Excel
        return dt.datetime(1899, 12, 30) + dt.timedelta(days=float(valor))
    s = str(valor).strip().replace("Z", "")
    s = re.sub(r"[+-]\d{2}:?\d{2}$", "", s) if re.search(r"T\d", s) else s
    for fmt in FORMATOS_DATA:
        try:
            return dt.datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


# ---------------------------------------------------------------------------------------------------------------------
# Arquivos
# ---------------------------------------------------------------------------------------------------------------------
def _texto_do_arquivo(caminho: str) -> str:
    with open(caminho, "rb") as f:
        bruto = f.read()
    if bruto[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return bruto.decode("utf-16")
    for cod in ("utf-8-sig", "cp1252"):
        try:
            return bruto.decode(cod)
        except UnicodeDecodeError:
            continue
    return bruto.decode("latin-1")


def ler_csv(caminho: str) -> list[list[str]]:
    texto = _texto_do_arquivo(caminho)
    amostra = texto[:4096]
    try:
        dialeto = csv.Sniffer().sniff(amostra, delimiters=",;\t")
    except csv.Error:
        dialeto = csv.excel
    return [linha for linha in csv.reader(io.StringIO(texto), dialeto) if any(c.strip() for c in linha)]


def ler_xlsx(caminho: str) -> list[list]:
    """Primeira planilha de um .xlsx, sem bibliotecas de fora."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(caminho) as z:
        comuns = []
        if "xl/sharedStrings.xml" in z.namelist():
            raiz = ElementTree.fromstring(z.read("xl/sharedStrings.xml"))
            for si in raiz.findall("m:si", ns):
                comuns.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
        folhas = sorted(n for n in z.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml$", n))
        raiz = ElementTree.fromstring(z.read(folhas[0]))
    linhas = []
    for row in raiz.iter("{%s}row" % ns["m"]):
        celulas = {}
        for c in row.findall("m:c", ns):
            ref = c.get("r", "")
            col = 0
            for ch in re.match(r"[A-Z]+", ref).group(0) if ref else "A":
                col = col * 26 + ord(ch) - 64
            v = c.find("m:v", ns)
            tipo = c.get("t")
            if tipo == "s" and v is not None:
                valor = comuns[int(v.text)]
            elif tipo == "inlineStr":
                valor = "".join(t.text or "" for t in c.iter("{%s}t" % ns["m"]))
            elif v is not None:
                try:
                    valor = float(v.text)
                except (TypeError, ValueError):
                    valor = v.text
            else:
                valor = ""
            celulas[col - 1] = valor
        if celulas:
            linha = [""] * (max(celulas) + 1)
            for k, val in celulas.items():
                linha[k] = val
            if any(str(x).strip() for x in linha):
                linhas.append(linha)
    return linhas


def _achar_cabecalho(linhas: list[list], apelidos: dict[str, str]) -> int:
    """Algumas exportações têm linhas de título antes do cabeçalho: pega a primeira com 2+ colunas conhecidas."""
    for i, linha in enumerate(linhas[:15]):
        if sum(1 for c in linha if normalizar(c) in apelidos) >= 2:
            return i
    return 0


def ler_planilha(caminho: str, plataforma: str, apelidos: dict[str, str]) -> tuple[list[dict], list[str]]:
    """-> (vídeos, colunas não reconhecidas)."""
    linhas = ler_xlsx(caminho) if caminho.lower().endswith(".xlsx") else ler_csv(caminho)
    if not linhas:
        return [], []
    i = _achar_cabecalho(linhas, apelidos)
    cab = linhas[i]
    mapa, ignoradas = {}, []
    for k, nome in enumerate(cab):
        campo = apelidos.get(normalizar(nome))
        if campo and campo not in mapa.values():
            mapa[k] = campo
        elif str(nome).strip():
            ignoradas.append(str(nome).strip())
    exportado_em = dt.datetime.fromtimestamp(os.path.getmtime(caminho))
    videos = []
    for linha in linhas[i + 1:]:
        v = {"plataforma": plataforma, "arquivo": os.path.basename(caminho), "exportado_em": exportado_em}
        for k, campo in mapa.items():
            bruto = linha[k] if k < len(linha) else ""
            if campo in INTEIROS:
                v[campo] = numero(bruto, inteiro=True)
            elif campo in PORCENTAGENS:
                x = numero(bruto)
                v[campo] = x * 100 if x is not None and 0 < x <= 1 and "%" not in str(bruto) and isinstance(bruto, float) else x
            elif campo in SEGUNDOS:
                v[campo] = segundos(bruto)
            elif campo == "data":
                v[campo] = data(bruto)
            else:
                v[campo] = str(bruto).strip()
        rotulo = normalizar(v.get("video_id", "") or v.get("titulo", ""))
        if rotulo in ("total", "totais", "totals", ""):
            continue
        videos.append(v)
    return videos, ignoradas


def ler_entrada(pasta: str, apelidos: dict[str, str] | None = None) -> tuple[list[dict], list[str]]:
    """Lê metricas/entrada/<plataforma>/*.csv|.xlsx. Para o mesmo vídeo, fica a exportação mais nova."""
    apelidos = apelidos or carregar_apelidos()
    todos, avisos = {}, []
    for plat in PLATAFORMAS:
        dirp = os.path.join(pasta, plat)
        if not os.path.isdir(dirp):
            continue
        for nome in sorted(os.listdir(dirp)):
            if not nome.lower().endswith((".csv", ".xlsx")):
                continue
            videos, ignoradas = ler_planilha(os.path.join(dirp, nome), plat, apelidos)
            if ignoradas:
                avisos.append(f"{plat}/{nome}: colunas não reconhecidas (acrescente em colunas.json se forem úteis): "
                              + ", ".join(ignoradas[:12]))
            if not videos:
                avisos.append(f"{plat}/{nome}: nenhum vídeo lido")
            for v in videos:
                chave = (plat, v.get("video_id") or normalizar(v.get("titulo", "")))
                if chave not in todos or v["exportado_em"] >= todos[chave]["exportado_em"]:
                    todos[chave] = v
    return list(todos.values()), avisos
