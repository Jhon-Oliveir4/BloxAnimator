"""Compila um episódio: roteiro (episodios/EPxxx.json) -> tempos exatos para o Studio e para a montagem.

Uso:  python montagem/compilar_episodio.py episodios/EP001.json [--sons sons/sons.json] [--sem-sons]

Saída em saida/<EP>/:
- <EP>.json   tudo em tempo absoluto: eventos do Studio (com número) e, para a montagem, sons, legendas e efeitos de tela;
- <EP>.luau   módulo para o Studio: os eventos do Studio + a biblioteca de poses e ações (o diretor toca isso);
- vozes/      a fala de cada personagem em bipes (gerada aqui, para o Studio saber o tempo de cada bipe).

Regras: docs/08-fluxo-gravacao-e-edicao.md (seções 4, 6.1 e 7), docs/04 (seções 3 a 5).
Para no primeiro erro de roteiro? Não: junta todos os erros e mostra de uma vez, com o plano e o evento.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import bipes  # noqa: E402
sys.path.insert(0, os.path.join(RAIZ, "metricas"))
import editorial

FPS = 60
PRE_ROLO = 1.0
TIPOS_ESTUDIO = {"camera", "clima", "posicionar", "anim", "andar", "rosto", "fala", "tremor", "flash", "objeto", "empurrar", "fim"}


def ler_json(caminho: str) -> dict:
    with open(caminho, encoding="utf8") as f:
        return json.load(f)


def camada_de(som: str) -> str:
    cat = som.split("/", 1)[0]
    return {"ambiente": "ambiente", "musica": "musica", "passo": "passo", "movimento": "movimento",
            "objetos": "objeto", "interface": "interface", "tela": "interface", "voz": "voz"}.get(cat, "efeito")


def ajuste_de(som: str, estilo: dict) -> float:
    cat = som.split("/", 1)[0]
    q = estilo["ajustes_quadros"].get(cat, 0)
    return q / FPS


def quebrar_linhas(texto: str, largura: int) -> list[str]:
    linhas, atual = [], ""
    for palavra in texto.split():
        if atual and len(atual) + 1 + len(palavra) > largura:
            linhas.append(atual)
            atual = palavra
        else:
            atual = (atual + " " + palavra).strip()
    if atual:
        linhas.append(atual)
    return linhas


class Compilador:
    def __init__(self, fonte: dict, estilo: dict, elenco: dict, biblioteca: dict, sons: dict | None, pasta_saida: str):
        self.f = fonte
        self.estilo = estilo
        self.elenco = elenco
        self.bib = biblioteca
        self.sons = sons  # None = sem biblioteca (só avisa)
        self.saida = pasta_saida
        self.teste = bool(fonte.get("teste"))
        self.sorteio = random.Random(fonte.get("semente", 0))
        self.erros: list[str] = []
        self.avisos: list[str] = []
        self.estudio: list[dict] = []
        self.sons_montagem: list[dict] = []
        self.legendas: list[dict] = []
        self.tela: list[dict] = []
        self.textos: list[dict] = []
        self.silencios: list[dict] = []
        self.falas: list[dict] = []
        self.ultimo_som: dict[str, str] = {}
        self.gerados: dict[str, str] = {}

    # ---------- ajuda ----------
    def regra(self, msg: str) -> None:
        """Regra de ritmo/estilo: erro num episódio, aviso num teste ou num episódio que copia o ritmo de um vídeo de
        referência ("ritmo_da_referencia": true, dublado com o áudio dele)."""
        (self.avisos if self.teste or self.f.get("ritmo_da_referencia") else self.erros).append(msg)

    def escolher_som(self, nome: str, onde: str) -> dict | None:
        if nome.startswith("gerado/"):
            return self.som_gerado(nome)
        if self.sons is None:
            self.avisos.append(f"{onde}: som '{nome}' sem biblioteca (rodou com --sem-sons); fica mudo")
            return None
        opcoes = sorted(k for k in self.sons if k == nome or re.fullmatch(re.escape(nome) + r"_\d+", k))
        if not opcoes:
            self.erros.append(f"{onde}: o som '{nome}' não existe na biblioteca (sons/sons.json)")
            return None
        if len(opcoes) > 1 and self.ultimo_som.get(nome) in opcoes:
            opcoes.remove(self.ultimo_som[nome])  # nunca o mesmo arquivo duas vezes seguidas
        chave = self.sorteio.choice(opcoes)
        self.ultimo_som[nome] = chave
        return {"chave": chave, **self.sons[chave]}

    def som_gerado(self, nome: str) -> dict:
        if nome not in self.gerados:
            pasta = os.path.join(self.saida, "gerados")
            os.makedirs(pasta, exist_ok=True)
            caminho = os.path.join(pasta, nome.split("/", 1)[1] + ".wav")
            if nome == "gerado/bipe_sync":
                bipes.salvar_wav(caminho, bipes.bipe_sync())
            else:
                self.erros.append(f"som gerado desconhecido: {nome}")
            self.gerados[nome] = caminho
        return {"chave": nome, "arquivo": self.gerados[nome], "ataque": 0.0, "pico_db": -0.9}

    def add_som(self, t: float, nome: str, onde: str, ev: dict | None = None, ref: int | None = None) -> None:
        ev = ev or {}
        info = self.escolher_som(nome, onde)
        ajuste = 0.0 if ev.get("sem_ajuste") else ajuste_de(nome, self.estilo)
        item = {"t": round(t + ajuste, 4), "som": nome, "camada": ev.get("camada") or camada_de(nome),
                "vol": ev.get("vol", 0), "pan": ev.get("pan", 0.0), "ref": ref, "onde": onde}
        if ev.get("ate") is not None:
            item["ate"] = ev["ate"]
        if info:
            item.update({"arquivo": info["arquivo"], "ataque": info.get("ataque", 0.0), "pico_db": info.get("pico_db", 0.0)})
        if ev.get("do_inicio"):
            item["ataque"] = 0.0  # o arquivo começa no t (dublagem com o áudio de referência: nada pode adiantar)
        self.sons_montagem.append(item)

    def add_estudio(self, t: float, tipo: str, **dados) -> dict:
        ev = {"t": round(t, 4), "tipo": tipo, **dados}
        self.estudio.append(ev)
        return ev

    def acao(self, nome: str, onde: str) -> dict | None:
        a = self.bib["acoes"].get(nome)
        if a is None:
            self.erros.append(f"{onde}: a ação '{nome}' não existe em animacoes/biblioteca.json")
        return a

    def personagem(self, quem: str, onde: str) -> dict | None:
        p = self.elenco["personagens"].get(quem)
        if p is None:
            self.erros.append(f"{onde}: '{quem}' não está no elenco (animacoes/elenco.json)")
        return p

    # ---------- eventos ----------
    def expandir(self, eventos: list[dict], base: float) -> list[tuple[float, dict]]:
        saida = []
        for ev in eventos:
            if ev.get("tipo") == "repetir":
                for k in range(int(ev.get("vezes", 1))):
                    saida += self.expandir(ev["eventos"], base + ev.get("t", 0) + k * ev["cada"])
            else:
                saida.append((base + ev.get("t", 0), ev))
        return saida

    def processar(self, t: float, ev: dict, onde: str, plano_fim: float) -> None:
        tipo = ev.get("tipo")
        if tipo == "som":
            self.add_som(t, ev["som"], onde, ev, ref=self.ref_no_tempo(t))
        elif tipo == "anim":
            self.ev_anim(t, ev, onde)
        elif tipo == "andar":
            self.ev_andar(t, ev, onde)
        elif tipo == "posicionar":
            self.add_estudio(t, "posicionar", quem=ev["quem"], marca="Ator_" + ev["marca"])
        elif tipo == "rosto":
            self.ev_rosto(t, ev, onde)
        elif tipo == "fala":
            self.ev_fala(t, ev, onde)
        elif tipo == "tremor":
            pre = self.estilo["tremores"].get(ev["nome"])
            if pre is None:
                self.erros.append(f"{onde}: tremor '{ev['nome']}' desconhecido ({', '.join(self.estilo['tremores'])})")
                return
            dur = ev.get("dur") or pre["dur"] or (plano_fim - t)
            self.add_estudio(t, "tremor", nome=ev["nome"], dur=round(dur, 4), forte=pre["forte"])
        elif tipo == "tela":
            self.ev_tela(t, ev, onde, plano_fim)
        elif tipo == "texto":
            self.textos.append({"t": round(t, 4), "texto": ev["texto"], "dur": ev.get("dur", self.estilo["texto"]["dur"]),
                                "ref": self.ref_no_tempo(t)})
        elif tipo == "silencio":
            self.silencios.append({"t": round(t, 4), "dur": ev["dur"]})
        elif tipo == "flash":
            self.add_estudio(t, "flash")
        elif tipo == "objeto":
            # adereço que sai da mão e voa até uma marca (a banana jogada no chão espatifa ao chegar)
            self.add_estudio(t, "objeto", quem=ev["quem"], objeto=ev.get("objeto", "Banana"), acao=ev.get("acao", "jogar"),
                             para="Ator_" + ev["para"], dur=ev.get("dur", 0.15), altura=ev.get("altura", 0.3),
                             giros=ev.get("giros", 1))
        elif tipo == "empurrar":
            # um adereço do elenco (a cadeira) desliza até uma marca, girando e balançando (studio/Diretor.luau)
            self.add_estudio(t, "empurrar", quem=ev["quem"], para="Ator_" + ev["para"], dur=ev.get("dur", 0.35),
                             giro=ev.get("giro", 0), tombar=ev.get("tombar", 15), lado=ev.get("lado", 1),
                             altura=ev.get("altura", 0.25))
        else:
            self.erros.append(f"{onde}: tipo de evento desconhecido '{tipo}'")

    def ref_no_tempo(self, t: float) -> int | None:
        """Som manual no mesmo instante de um evento do Studio anda junto com ele (trava 4)."""
        for e in self.estudio:
            if abs(e["t"] - t) < 1e-6 and e["tipo"] not in ("camera", "clima", "posicionar"):
                return id(e)
        return None

    def ev_anim(self, t: float, ev: dict, onde: str) -> None:
        a = self.acao(ev["anim"], onde)
        if a is None or self.personagem(ev["quem"], onde) is None:
            return
        marcas = a.get("marcas", {})
        inicio = t
        if ev.get("ancora"):
            if ev["ancora"] not in marcas:
                self.erros.append(f"{onde}: a ação '{ev['anim']}' não tem a marca '{ev['ancora']}'")
                return
            inicio = t - marcas[ev["ancora"]] / FPS
        e = self.add_estudio(inicio, "anim", quem=ev["quem"], anim=ev["anim"])
        for marca, som in a.get("sons", {}).items():
            if ev.get("sem_sons"):
                break
            self.add_som(inicio + marcas[marca] / FPS, som, f"{onde} (marca {marca})", ref=id(e))

    def ev_andar(self, t: float, ev: dict, onde: str) -> None:
        modo = ev.get("modo", "andar")
        a = self.acao(modo, onde)
        p = self.personagem(ev["quem"], onde)
        if a is None or p is None:
            return
        if not a.get("ciclo"):
            self.erros.append(f"{onde}: '{modo}' não é um ciclo de passos")
            return
        dur = float(ev["dur"])
        ciclo = 2.0 / (p["passos_s"] * a.get("ritmo", 1.0))
        e = self.add_estudio(t, "andar", quem=ev["quem"], para="Ator_" + ev["para"], dur=dur, modo=modo,
                             ciclo=round(ciclo, 5))
        chao = ev.get("chao", "madeira")
        if ev.get("sem_sons"):  # episódio dublado com o áudio de outro vídeo: sem som de passo
            return
        for marca, fracao in sorted(a.get("marcas", {}).items(), key=lambda x: x[1]):
            k = 0
            while True:
                tp = t + (k + fracao) * ciclo
                if tp > t + dur - 1e-6:
                    break
                self.add_som(tp, f"passo/{chao}", f"{onde} ({marca})", {"pan": ev.get("pan", 0.0)}, ref=id(e))
                k += 1

    def ev_rosto(self, t: float, ev: dict, onde: str) -> None:
        lista = ev.get("rostos") or [ev.get("rosto")]
        cada = ev.get("cada", 0.45)
        for i, r in enumerate(lista):
            if r not in self.elenco["rostos"]:
                self.erros.append(f"{onde}: rosto '{r}' fora do kit ({', '.join(self.elenco['rostos'])})")
                continue
            self.add_estudio(t + i * cada, "rosto", quem=ev["quem"], rosto=r)
        if len(lista) > 1 and not (0.3 <= cada <= 0.6):
            self.regra(f"{onde}: troca de rosto a cada {cada} s (o padrão é de 0,3 a 0,6 s)")

    def ev_fala(self, t: float, ev: dict, onde: str) -> None:
        p = self.personagem(ev["quem"], onde)
        if p is None:
            return
        perfil = ev.get("perfil", "normal")
        texto = ev["texto"]
        tempos = bipes.tempos_dos_bipes(texto, p, perfil)
        dur = bipes.duracao(texto, p, perfil)
        regras = self.estilo["regras"]
        if dur > regras["fala_max_s"]:
            self.erros.append(f"{onde}: a fala '{texto}' dura {dur:.2f} s (máximo {regras['fala_max_s']} s): quebre em duas")
        if len(texto.split()) > regras["fala_max_palavras"]:
            self.regra(f"{onde}: a fala '{texto}' tem mais de {regras['fala_max_palavras']} palavras")
        n = len(self.falas)
        pasta = os.path.join(self.saida, "vozes")
        os.makedirs(pasta, exist_ok=True)
        arquivo = os.path.join(pasta, f"fala_{n:03d}_{ev['quem']}.wav")
        semente = self.f.get("semente", 0) * 1000 + n
        bipes.salvar_wav(arquivo, bipes.sintetizar(texto, p, self.elenco["tom_base_hz"], perfil, semente))
        e = self.add_estudio(t, "fala", quem=ev["quem"], bipes=[round(t + x, 4) for x in tempos])
        self.sons_montagem.append({"t": round(t, 4), "som": f"voz/{ev['quem']}", "camada": "voz", "vol": ev.get("vol", 0),
                                   "pan": ev.get("pan", p.get("pan", 0.0)), "ref": id(e), "onde": onde,
                                   "arquivo": arquivo, "ataque": 0.0, "pico_db": -0.9})
        linhas = quebrar_linhas(f"“{texto}”", self.estilo["fala"]["max_chars_linha"])
        if len(linhas) > self.estilo["fala"]["max_linhas"]:
            self.erros.append(f"{onde}: a legenda de '{texto}' não cabe em {self.estilo['fala']['max_linhas']} linhas")
        fim = t + dur + self.estilo["fala"]["sai_depois"]
        self.legendas.append({"t": round(t, 4), "fim": round(fim, 4), "linhas": linhas, "quem": ev["quem"], "ref": id(e)})
        self.falas.append({"t": t, "fim": t + dur, "quem": ev["quem"], "perfil": perfil, "onde": onde})

    def ev_tela(self, t: float, ev: dict, onde: str, plano_fim: float) -> None:
        ef = self.estilo["efeitos"]
        nome = ev["efeito"]
        padrao = {"clarao": ef["clarao_quadros"] / FPS, "impacto": ef["impacto_quadros"] / FPS,
                  "zoom_soco": (ef["zoom_soco"]["ida"] + ef["zoom_soco"]["volta"]) / FPS}
        if nome in padrao:
            dur = padrao[nome]
        elif nome in ("linhas", "raios"):
            dur = ev.get("dur") or (plano_fim - t)
        else:
            self.erros.append(f"{onde}: efeito de tela '{nome}' desconhecido (clarao, impacto, zoom_soco, linhas, raios)")
            return
        self.tela.append({"t": round(t, 4), "efeito": nome, "dur": round(dur, 4), "ref": self.ref_no_tempo(t)})

    # ---------- conferências (docs/08, seção 6.1) ----------
    def conferir(self, planos: list[dict], duracao: float) -> None:
        self.erros.extend(editorial.erros(self.f, duracao))
        if not self.teste:
            for i in range(2, len(planos)):
                if len({(p["camera"], p.get("mover")) for p in planos[i-2:i+1]}) == 1:
                    self.avisos.append(f"plano {i+1}: terceiro enquadramento igual. Teste o contracampo da reação")
            tipos = {e["tipo"] for e in self.estudio}
            if "rosto" not in tipos and self.f.get("elenco"):
                self.avisos.append("Sem mudança de expressão. Teste olhar antes da virada e reação depois")
            if not self.sons_montagem:
                self.avisos.append("Confira a mixagem externa ou marque o silêncio antes do impacto")
        r = self.estilo["regras"]
        for i, p in enumerate(planos, 1):
            troca = any(e.get("tipo") == "rosto" and e.get("rostos") for e in p.get("eventos", []))
            maximo = r["plano_max_troca_de_rosto"] if troca else r["plano_max"]
            if not (r["plano_min"] - 1e-6 <= p["dur"] <= maximo + 1e-6):
                self.regra(f"plano {i}: dura {p['dur']} s (o padrão é de {r['plano_min']} a {maximo} s)")
        acao = [e for e in self.estudio if e["tipo"] in ("anim", "andar", "fala", "tremor", "flash") and e["t"] < 1.0]
        acao += [e for e in self.tela if e["t"] < 1.0]
        if r["acao_no_primeiro_segundo"] and not acao:
            self.regra("o 1º segundo não tem ação (o gancho começa no quadro 1)")
        claroes = sorted(e["t"] for e in self.tela if e["efeito"] == "clarao") + \
            sorted(e["t"] for e in self.estudio if e["tipo"] == "flash")
        claroes.sort()
        for i in range(len(claroes)):
            if sum(1 for x in claroes if claroes[i] <= x < claroes[i] + 1.0) > r["claroes_por_segundo"]:
                self.erros.append(f"mais de {r['claroes_por_segundo']} clarões em 1 s a partir de {claroes[i]:.2f} s")
                break
        fortes = sorted(e["t"] for e in self.estudio if e["tipo"] == "tremor" and e.get("forte"))
        for i in range(len(fortes)):
            if sum(1 for x in fortes if fortes[i] <= x < fortes[i] + 60) > r["tremores_fortes_por_minuto"]:
                self.erros.append(f"mais de {r['tremores_fortes_por_minuto']} tremores fortes no minuto a partir de {fortes[i]:.2f} s")
                break
        whooshes = sorted(s["t"] for s in self.sons_montagem if s["som"].startswith("movimento/whoosh"))
        for a, b in zip(whooshes, whooshes[1:]):
            if b - a < r["whoosh_min_s"]:
                self.erros.append(f"dois whooshes a {b - a:.2f} s um do outro (em {a:.2f} s); o mínimo é {r['whoosh_min_s']} s")
        falas = sorted(self.falas, key=lambda x: x["t"])
        pausa = self.estilo["fala"]["pausa_entre_falantes"]
        for a, b in zip(falas, falas[1:]):
            if a["quem"] != b["quem"] and b["t"] - a["fim"] < pausa - 1e-6:
                self.regra(f"{b['onde']}: {b['quem']} fala {max(0.0, b['t'] - a['fim']):.2f} s depois de {a['quem']} "
                           f"(pausa mínima {pausa} s)")
        impactos = [s["t"] for s in self.sons_montagem if s["camada"] == "efeito" and s["som"].startswith("impacto/")]
        for fa in falas:
            for ti in impactos:
                if fa["t"] - 0.1 < ti < fa["fim"]:
                    self.avisos.append(f"{fa['onde']}: bipe em cima de impacto em {ti:.2f} s (a voz deve parar 0,1 s antes)")
        gritos = sum(1 for fa in falas if fa["perfil"] in ("grito", "brava"))
        if gritos > r["gritos_por_episodio"]:
            self.regra(f"{gritos} falas de grito/brava (máximo {r['gritos_por_episodio']} por episódio)")
        curto = self.f.get("corteCurto") or []
        total = sum(b - a for a, b in curto)
        for a, b in curto:
            if not (0 <= a < b <= duracao + 1e-6):
                self.erros.append(f"corte curto [{a}, {b}] fora do episódio (0 a {duracao} s)")
        if curto and not (r["curto_min"] <= total <= r["curto_max"]):
            self.regra(f"o corte curto tem {total:.1f} s (o padrão é de {r['curto_min']} a {r['curto_max']} s)")

    # ---------- principal ----------
    def compilar(self) -> dict:
        planos = self.f["planos"]
        t = 0.0
        for quem, marca in (self.f.get("elenco") or {}).items():
            if self.personagem(quem, "elenco"):
                self.add_estudio(0.0, "posicionar", quem=quem, marca="Ator_" + marca)
        for i, p in enumerate(planos, 1):
            fim = t + p["dur"]
            if p.get("clima"):
                self.add_estudio(t, "clima", nome=p["clima"])
            cam = {"marca": "Camera_" + p["camera"], "dur": p["dur"]}
            for k in ("fov", "mover", "quanto", "inclinar"):
                if p.get(k) is not None:
                    cam[k] = p[k]
            self.add_estudio(t, "camera", **cam)
            # Studio primeiro (os sons do mesmo instante se prendem a eles), depois o resto.
            itens = self.expandir(p.get("eventos", []), t)
            itens.sort(key=lambda x: (x[0], x[1].get("tipo") == "som"))
            for j, (te, ev) in enumerate(itens, 1):
                if te > fim + 1e-6:
                    self.erros.append(f"plano {i}, evento {j}: começa em {te - t:.2f} s, depois do fim do plano ({p['dur']} s)")
                self.processar(te, ev, f"plano {i}, evento {j} ({ev.get('tipo')})", fim)
            t = fim
        duracao = round(t, 4)
        self.add_estudio(duracao, "fim")
        self.conferir(planos, duracao)

        # números dos eventos do Studio, na ordem do tempo (o registro da tomada usa esses números)
        self.estudio.sort(key=lambda e: e["t"])
        numero = {}
        for n, e in enumerate(self.estudio, 1):
            numero[id(e)] = n
        for lista in (self.sons_montagem, self.legendas, self.tela, self.textos):
            for s in lista:
                s["ref"] = numero.get(s["ref"]) if s.get("ref") else None
        for n, e in enumerate(self.estudio, 1):
            e["id"] = n
        for s in self.sons_montagem:
            if s.get("t", 0) < 0:
                s["t"] = 0.0
        self.sons_montagem.sort(key=lambda s: s["t"])
        return {
            "episodio": self.f["episodio"], "fps": FPS, "preRolo": PRE_ROLO, "duracao": duracao,
            "identidade": self.estilo["identidade"],
            "teste": self.teste, "titulo": self.f.get("titulo"), "aderecos": self.f.get("aderecos") or [], "corteCurto": self.f.get("corteCurto") or [],
            "estudio": self.estudio,
            "montagem": {"sons": self.sons_montagem, "legendas": self.legendas, "tela": sorted(self.tela, key=lambda e: e["t"]),
                         "textos": self.textos, "silencios": self.silencios},
            "avisos": self.avisos, "erros": self.erros,
        }


# ---------- módulo Luau ----------
IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
RESERVADAS = {"and", "break", "do", "else", "elseif", "end", "false", "for", "function", "if", "in", "local", "nil",
              "not", "or", "repeat", "return", "then", "true", "until", "while", "continue", "type", "export"}


def para_luau(v, nivel: int = 0) -> str:
    ind = "\t" * (nivel + 1)
    if v is None:
        return "nil"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            raise ValueError("número inválido")
        return repr(v)
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        if not v:
            return "{}"
        simples = all(not isinstance(x, (dict, list)) for x in v)
        if simples:
            return "{" + ", ".join(para_luau(x) for x in v) + "}"
        return "{\n" + "".join(f"{ind}{para_luau(x, nivel + 1)},\n" for x in v) + "\t" * nivel + "}"
    if isinstance(v, dict):
        if not v:
            return "{}"
        partes = []
        for k, x in v.items():
            if str(k).startswith("_"):
                continue
            chave = k if IDENT.match(k) and k not in RESERVADAS else f"[{json.dumps(k, ensure_ascii=False)}]"
            partes.append(f"{ind}{chave} = {para_luau(x, nivel + 1)},\n")
        return "{\n" + "".join(partes) + "\t" * nivel + "}"
    raise TypeError(type(v))


def escrever_luau(caminho: str, comp: dict, biblioteca: dict, elenco: dict, estilo: dict) -> None:
    passos = {k: v["passos_s"] for k, v in elenco["personagens"].items()}
    modulo = {
        "episodio": comp["episodio"], "fps": comp["fps"], "preRolo": comp["preRolo"], "duracao": comp["duracao"],
        "identidade": comp["identidade"],
        "eventos": comp["estudio"], "aderecos": comp.get("aderecos") or [], "poses": biblioteca["poses"], "acoes": biblioteca["acoes"], "passos": passos,
    }
    with open(caminho, "w", encoding="utf8", newline="\n") as f:
        f.write(f"-- Gerado por montagem/compilar_episodio.py a partir de episodios/{comp['episodio']}.json. Não edite à mão.\n")
        f.write("-- No Studio: ModuleScript ServerStorage.BloxAnimator_Episodios." + comp["episodio"] + "\n")
        f.write("return " + para_luau(modulo) + "\n")


def compilar_arquivo(fonte_path: str, sons_path: str | None, sem_sons: bool, saida_raiz: str | None = None) -> tuple[dict, str]:
    fonte = ler_json(fonte_path)
    ep = fonte["episodio"]
    pasta = os.path.join(saida_raiz or os.path.join(RAIZ, "saida"), ep)
    os.makedirs(pasta, exist_ok=True)
    estilo = ler_json(os.path.join(AQUI, "estilo.json"))
    elenco = ler_json(os.path.join(RAIZ, "animacoes", "elenco.json"))
    biblioteca = ler_json(os.path.join(RAIZ, "animacoes", "biblioteca.json"))
    sons = None
    if not sem_sons:
        caminho = sons_path or os.path.join(RAIZ, "sons", "sons.json")
        sons = ler_json(caminho) if os.path.exists(caminho) else {}
    conferir_biblioteca(biblioteca)
    comp = Compilador(fonte, estilo, elenco, biblioteca, sons, pasta).compilar()
    with open(os.path.join(pasta, f"{ep}.json"), "w", encoding="utf8", newline="\n") as f:
        json.dump(comp, f, ensure_ascii=False, indent=1)
    escrever_luau(os.path.join(pasta, f"{ep}.luau"), comp, biblioteca, elenco, estilo)
    return comp, pasta


def conferir_biblioteca(bib: dict) -> None:
    juntas = {"tronco", "cabeca", "bracoE", "bracoD", "pernaE", "pernaD", "raiz"}
    for nome, pose in bib["poses"].items():
        for j, v in pose.items():
            if j not in juntas or len(v) != 3:
                raise SystemExit(f"biblioteca: a pose '{nome}' tem '{j}' inválido")
    for nome, a in bib["acoes"].items():
        qs = [c["q"] for c in a["chaves"]]
        if qs != sorted(qs):
            raise SystemExit(f"biblioteca: as chaves da ação '{nome}' estão fora de ordem")
        for c in a["chaves"]:
            if c["pose"] not in bib["poses"]:
                raise SystemExit(f"biblioteca: a ação '{nome}' usa a pose '{c['pose']}', que não existe")
        for m in a.get("sons", {}):
            if m not in a.get("marcas", {}):
                raise SystemExit(f"biblioteca: a ação '{nome}' liga som à marca '{m}', que não existe")


def contar_repetidos(lista: list[str]) -> list[tuple[str, int]]:
    """Junta avisos iguais (ex.: o mesmo passo sem som 8 vezes), sem perder a ordem."""
    contagem: dict[str, int] = {}
    for item in lista:
        chave = re.sub(r"evento \d+", "evento", item)
        contagem[chave] = contagem.get(chave, 0) + 1
    return list(contagem.items())


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("episodio", help="episodios/EPxxx.json")
    p.add_argument("--sons", help="biblioteca de sons (padrão: sons/sons.json)")
    p.add_argument("--sem-sons", action="store_true", help="compila sem a biblioteca de sons (os sons ficam mudos)")
    a = p.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    comp, pasta = compilar_arquivo(a.episodio, a.sons, a.sem_sons)
    print(f"{comp['episodio']}: {comp['duracao']} s, {len(comp['estudio'])} eventos no Studio, "
          f"{len(comp['montagem']['sons'])} sons, {len(comp['montagem']['legendas'])} falas -> {pasta}")
    for av, n in contar_repetidos(comp["avisos"]):
        print(" aviso:", av + (f" (x{n})" if n > 1 else ""))
    if comp["erros"]:
        print("\nO ROTEIRO TEM ERROS (corrija e compile de novo):")
        for e in comp["erros"]:
            print(" -", e)
        sys.exit(1)
    print("Pronto para gravar.")


if __name__ == "__main__":
    main()
