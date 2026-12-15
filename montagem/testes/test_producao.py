"""Testes da produção que rodam sem FFmpeg e sem Studio.

Rodar:  python -m unittest discover -s montagem/testes -v
"""
from __future__ import annotations

import array
import base64
import hashlib
import json
import os
import struct
import sys
import tempfile
import unittest
import wave

AQUI = os.path.dirname(os.path.abspath(__file__))
MONTAGEM = os.path.dirname(AQUI)
RAIZ = os.path.dirname(MONTAGEM)
sys.path.insert(0, MONTAGEM)

import bipes  # noqa: E402
import conferir_gravacao as cg  # noqa: E402
import gerar_sons as gs  # noqa: E402
import compilar_episodio as ce  # noqa: E402
import montar_short as ms  # noqa: E402
import obs_controle as obs  # noqa: E402

ELENCO = ce.ler_json(os.path.join(RAIZ, "animacoes", "elenco.json"))
BIB = ce.ler_json(os.path.join(RAIZ, "animacoes", "biblioteca.json"))
ESTILO = ce.ler_json(os.path.join(MONTAGEM, "estilo.json"))


def biblioteca_falsa(pasta: str, nomes: list[str]) -> str:
    """sons.json com um clique curto por som (ataque de 10 ms, para provar a compensação)."""
    sons = {}
    for nome in nomes:
        arq = os.path.join(pasta, nome.replace("/", "_") + ".wav")
        amostras = [0.0] * 480 + [0.8] + [0.0] * 2000
        bipes.salvar_wav(arq, amostras)
        sons[nome] = {"arquivo": arq, "ataque": 0.01, "pico_db": -1.9, "dur": len(amostras) / 48000}
    caminho = os.path.join(pasta, "sons.json")
    with open(caminho, "w", encoding="utf8") as f:
        json.dump(sons, f)
    return caminho


SONS_DEMO = ["ambiente/casa_dia", "musica/leve", "objetos/almofada", "impacto/revelacao", "passo/madeira", "impacto/tombo",
             "passo/batida_pe", "impacto/brilho_heroi", "movimento/whoosh_forte", "passo/aterrissa",
             # sons baixados, fora do git (sons/LEIA.md): memes e músicas do Kevin MacLeod usados no DEMO
             "memes/anime_wow", "memes/bode", "memes/cano_metal", "memes/correndo", "memes/credito_social",
             "memes/escorregao", "memes/fahhh", "memes/hehe_boi", "memes/huh", "memes/pop", "memes/rizz",
             "memes/vine_boom", "musica/km_dedo_duro", "musica/km_macacos"]


class TesteBiblioteca(unittest.TestCase):
    def test_biblioteca_valida(self):
        ce.conferir_biblioteca(BIB)

    def test_toda_pose_tem_tres_valores(self):
        for nome, pose in BIB["poses"].items():
            for junta, v in pose.items():
                self.assertEqual(len(v), 3, (nome, junta))


class TesteBipes(unittest.TestCase):
    def test_mesma_semente_mesmo_som(self):
        v = ELENCO["personagens"]["Zuko"]
        a = bipes.sintetizar("Oi tudo bem?", v, 330, "pergunta", 5)
        b = bipes.sintetizar("Oi tudo bem?", v, 330, "pergunta", 5)
        self.assertEqual(a, b)

    def test_bipes_cabem_no_audio(self):
        v = ELENCO["personagens"]["Vexa"]
        tempos = bipes.tempos_dos_bipes("whatever bro", v)
        som = bipes.sintetizar("whatever bro", v, 330)
        self.assertGreaterEqual(len(som) / 48000, tempos[-1] + v["length"] - 1e-3)

    def test_grito_mais_agudo_e_mais_bipes(self):
        v = ELENCO["personagens"]["Ruby"]
        self.assertGreater(len(bipes.tempos_dos_bipes("BETO VEM", v, "grito")), len(bipes.tempos_dos_bipes("BETO VEM", v)))

    def test_latido(self):
        v = ELENCO["personagens"]["Snuffles"]
        self.assertEqual(len(bipes.tempos_dos_bipes("uof", v)), 1)

    def test_miado(self):
        v = ELENCO["personagens"]["Wafflez"]
        self.assertEqual(len(bipes.tempos_dos_bipes("Miau miau miau!", v)), 2)
        som = bipes.sintetizar("Miau!", v, 330, perfil="normal", semente=3)
        self.assertGreater(len(som), 1000)


class TesteCompilador(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.sons = biblioteca_falsa(self.tmp.name, SONS_DEMO)

    def tearDown(self):
        self.tmp.cleanup()

    def compilar(self, nome):
        return ce.compilar_arquivo(os.path.join(RAIZ, "episodios", f"{nome}.json"), self.sons, False, self.tmp.name)

    def test_ep000(self):
        comp, pasta = self.compilar("EP000")
        self.assertEqual(comp["erros"], [])
        flashes = [e for e in comp["estudio"] if e["tipo"] == "flash"]
        bips = [s for s in comp["montagem"]["sons"] if s["som"] == "gerado/bipe_sync"]
        self.assertEqual(len(flashes), 19)
        self.assertEqual([f["t"] for f in flashes], [b["t"] for b in bips])  # mesmo instante, sem ajuste
        ids = {e["id"]: e for e in comp["estudio"]}
        self.assertTrue(all(ids[b["ref"]]["tipo"] == "flash" for b in bips))  # cada bipe segue o seu clarão
        self.assertTrue(os.path.exists(os.path.join(pasta, "EP000.luau")))

    def test_demo_sem_erros_e_regras(self):
        comp, _ = self.compilar("DEMO")
        self.assertEqual(comp["erros"], [])
        sons = comp["montagem"]["sons"]
        # tombo: a marca Impacto (q=16) cai em 2.2 s do plano 3 (que começa em 4.2), e o impacto entra 1 quadro antes
        tombo = next(s for s in sons if s["som"] == "impacto/tombo")
        self.assertAlmostEqual(tombo["t"], 4.2 + 2.2 - 1 / 60, places=3)
        anim = next(e for e in comp["estudio"] if e.get("anim") == "tropecar_e_cair")
        self.assertAlmostEqual(anim["t"], 6.4 - 16 / 60, places=3)
        # whoosh 5 quadros antes da marca Solta
        wh = next(s for s in sons if s["som"] == "movimento/whoosh_forte")
        chinelo = next(e for e in comp["estudio"] if e.get("anim") == "lancar_chinelo")
        self.assertAlmostEqual(wh["t"], chinelo["t"] + 13 / 60 - 5 / 60, places=3)
        # passos da corrida de desenho: 2.2 passos/s do Bubba? não: Bubba 1.5 passos/s x ritmo 3.0 -> ciclo de 2/4.5 s
        passos = [s for s in sons if s["som"] == "passo/madeira"]
        ciclo = 2 / (1.5 * 3.0)
        self.assertEqual(len(passos), len([k for k in range(20) if k * ciclo / 2 < 1.6 - 1e-6]))
        # legendas com aspas e o tempo do 1º bipe
        lg = comp["montagem"]["legendas"][0]
        self.assertTrue(lg["linhas"][0].startswith("“"))
        self.assertTrue(all(s["ref"] for s in sons if s["camada"] == "voz"))

    def test_regras_derrubam_episodio_de_verdade(self):
        fonte = ce.ler_json(os.path.join(RAIZ, "episodios", "DEMO.json"))
        fonte["teste"] = False
        fonte["planos"][0]["dur"] = 5.0
        fonte["planos"][0]["eventos"].append({"t": 0.1, "tipo": "fala", "quem": "Bubba",
                                              "texto": "this is a very very long line that never ends ok and goes on and on forever and ever", "perfil": "normal"})
        caminho = os.path.join(self.tmp.name, "RUIM.json")
        fonte["episodio"] = "RUIM"
        with open(caminho, "w", encoding="utf8") as f:
            json.dump(fonte, f)
        comp, _ = ce.compilar_arquivo(caminho, self.sons, False, self.tmp.name)
        texto = " | ".join(comp["erros"])
        self.assertIn("plano 1: dura 5.0 s", texto)
        self.assertIn("quebre em duas", texto)
        self.assertIn("corte curto", texto)

    def test_som_inexistente_e_erro(self):
        fonte = {"episodio": "X", "planos": [{"camera": "Estudio_Medio", "dur": 2.0, "eventos": [
            {"t": 0.1, "tipo": "som", "som": "impacto/nao_existe"}]}]}
        caminho = os.path.join(self.tmp.name, "X.json")
        with open(caminho, "w", encoding="utf8") as f:
            json.dump(fonte, f)
        comp, _ = ce.compilar_arquivo(caminho, self.sons, False, self.tmp.name)
        self.assertTrue(any("nao_existe" in e for e in comp["erros"]))

    def test_luau_tem_eventos_e_biblioteca(self):
        _, pasta = self.compilar("DEMO")
        with open(os.path.join(pasta, "DEMO.luau"), encoding="utf8") as f:
            texto = f.read()
        self.assertTrue(texto.split("\n", 2)[2].startswith("return {"))
        for chave in ("eventos = {", "poses = {", "acoes = {", "passos = {", 'tipo = "andar"', "ciclo = "):
            self.assertIn(chave, texto)

    def test_variacoes_nao_repetem(self):
        pasta = self.tmp.name
        nomes = ["impacto/pof_1", "impacto/pof_2", "impacto/pof_3"]
        sons = biblioteca_falsa(pasta, nomes)
        fonte = {"episodio": "V", "teste": True, "planos": [{"camera": "Estudio_Medio", "dur": 3.0, "eventos": [
            {"t": 0.2 * k, "tipo": "som", "som": "impacto/pof"} for k in range(10)]}]}
        caminho = os.path.join(pasta, "V.json")
        with open(caminho, "w", encoding="utf8") as f:
            json.dump(fonte, f)
        comp, _ = ce.compilar_arquivo(caminho, sons, False, pasta)
        arquivos = [s["arquivo"] for s in comp["montagem"]["sons"]]
        self.assertTrue(all(a != b for a, b in zip(arquivos, arquivos[1:])))


class TesteMontagem(unittest.TestCase):
    def test_registro_e_tempo_real(self):
        texto = "12:00:01 -- BLOX|EP9|3|anim|1.0170\nlixo\nBLOX|EP9|TRANCO|2.5000|33.4\nBLOX|EP9|FIM|claquete|10.0\nBLOX|OUTRO|3|x|9"
        reg = ms.ler_registro(texto, "EP9")
        self.assertEqual(reg["reais"], {3: 1.017})
        self.assertEqual(reg["trancos"], [2.5])
        comp = {"estudio": [{"id": 3, "t": 1.0}], "montagem": {
            "sons": [{"t": 1.2, "ref": 3}, {"t": 5.0, "ref": None}], "legendas": [{"t": 1.0, "fim": 2.0, "ref": 3}],
            "tela": [], "textos": []}}
        info = ms.aplicar_tempos_reais(comp, reg["reais"])
        self.assertAlmostEqual(comp["montagem"]["sons"][0]["t"], 1.217)
        self.assertEqual(comp["montagem"]["sons"][1]["t"], 5.0)
        self.assertAlmostEqual(comp["montagem"]["legendas"][0]["fim"], 2.017)
        self.assertAlmostEqual(info["maior_desvio_s"], 0.017)

    def test_ass_titulo_com_destaque(self):
        comp = {"duracao": 10.0, "titulo": {"texto": "When Dad loses the remote", "destaque": "remote"},
                "montagem": {"legendas": [{"t": 1.0, "fim": 2.0, "linhas": ["“Hi!”"]}],
                             "textos": [{"t": 3.0, "texto": "BONK!", "dur": 0.6}]}}
        ass = ms.gerar_ass(comp, ESTILO)
        self.assertIn("{\\c&H002A2AFF}remote", ass.replace("&H00", "&H00"))
        self.assertNotIn(",Fala,", ass)  # legenda das falas desligada no estilo (pedido do dono, 14/12/2026)
        self.assertIn("Marca,,0,0,0,,{\\an7", ass)  # marca d'água do canal no vídeo todo
        self.assertIn("@GLARPE", ass)
        com_legenda = json.loads(json.dumps(ESTILO))
        com_legenda["fala"]["legenda"] = True
        self.assertIn("Dialogue: 1,0:00:01.00,0:00:02.00,Fala", ms.gerar_ass(comp, com_legenda))
        self.assertIn("BONK!", ass)
        self.assertIn("PlayResY: 1920", ass)

    def test_tempo_ass(self):
        self.assertEqual(ms.tempo_ass(62.346), "0:01:02.35")

    def test_zoom_soco(self):
        z = ms.expr_zoom([1.0], ESTILO)
        self.assertTrue(z.startswith("1+if(between(t,1.0000,1.1000)"))
        self.assertEqual(ms.expr_zoom([], ESTILO), "1")

    def test_filtro_video(self):
        comp = {"preRolo": 1.0, "duracao": 5.0, "montagem": {"tela": [
            {"t": 1.0, "efeito": "zoom_soco", "dur": 0.27}, {"t": 2.0, "efeito": "clarao", "dur": 0.1},
            {"t": 2.5, "efeito": "impacto", "dur": 0.033}, {"t": 3.0, "efeito": "linhas", "dur": 1.0}]}}
        conferido = {"quadro_zero": 100, "ffmpeg_recorte": "crop=1080:1920:10:20,scale=1080:1920:flags=lanczos"}
        g = ms.filtro_video(comp, conferido, ESTILO, {"linhas": 2})
        self.assertIn("trim=start_frame=160:end_frame=460", g)
        self.assertIn("[2:v]fps=60,format=rgba", g)  # linhas: sequência de desenhos levada a 60 qps
        self.assertIn("ass=legendas.ass", g)
        self.assertTrue(g.endswith("[v]"))

    def test_mixagem_na_amostra_exata(self):
        with tempfile.TemporaryDirectory() as tmp:
            arq = os.path.join(tmp, "clique.wav")
            bipes.salvar_wav(arq, [0.0] * 480 + [1.0] + [0.0] * 100)  # ataque em 10 ms
            original = ms.decodificar

            def falso(caminho, cache):
                with wave.open(caminho) as w:
                    n = w.getnframes()
                    vals = struct.unpack(f"<{n}h", w.readframes(n))
                out = array.array("f")
                for v in vals:
                    out.extend([v / 32767, v / 32767])
                return out
            ms.decodificar = falso
            try:
                comp = {"duracao": 2.0, "montagem": {"sons": [
                    {"t": 1.0, "som": "impacto/x", "camada": "efeito", "arquivo": arq, "ataque": 0.01, "pico_db": 0.0}],
                    "silencios": []}}
                mix, _ = ms.mixar(comp, ESTILO, tmp)
            finally:
                ms.decodificar = original
            esquerda = mix[0::2]
            pico = max(range(len(esquerda)), key=lambda i: abs(esquerda[i]))
            self.assertEqual(pico, 48000)  # o ataque cai exatamente em 1,000 s

    def test_wav_float(self):
        with tempfile.TemporaryDirectory() as tmp:
            arq = os.path.join(tmp, "x.wav")
            ms.salvar_wav_float(arq, array.array("f", [0.0, 0.5] * 10))
            with open(arq, "rb") as f:
                dados = f.read()
            self.assertEqual(dados[:4], b"RIFF")
            self.assertEqual(struct.unpack("<H", dados[20:22])[0], 3)  # ponto flutuante
            self.assertEqual(len(dados), 44 + 80)

    def test_picos_de_brilho(self):
        self.assertEqual(ms.picos_de_brilho([10, 10, 200, 200, 10, 250], 60), [round(2 / 60, 4), round(5 / 60, 4)])


class TesteBibliotecaDeSons(unittest.TestCase):
    def test_todo_som_usado_existe_no_catalogo(self):
        import glob
        import re as _re
        usados = set()
        for arq in glob.glob(os.path.join(RAIZ, "animacoes", "*.json")) + glob.glob(os.path.join(RAIZ, "episodios", "*.json")):
            with open(arq, encoding="utf8") as f:
                usados |= set(_re.findall(r'"((?:impacto|movimento|passo|objetos|ambiente|musica|interface)/[a-z_]+)"', f.read()))
        usados.add("passo/madeira")  # chão padrão do andar
        usados = {u for u in usados if not u.startswith("musica/km_")}  # músicas baixadas, fora do git (sons/LEIA.md)
        self.assertEqual(sorted(usados - set(gs.CATALOGO)), [])

    def test_gera_igual_e_le_sem_ffmpeg(self):
        with tempfile.TemporaryDirectory() as tmp:
            gs.gerar(os.path.join(tmp, "a"), {"impacto/bonk", "passo/grama"})
            gs.gerar(os.path.join(tmp, "b"), {"impacto/bonk", "passo/grama"})
            for nome in ("impacto/bonk_1.wav", "passo/grama_6.wav"):
                with open(os.path.join(tmp, "a", nome), "rb") as f1, open(os.path.join(tmp, "b", nome), "rb") as f2:
                    self.assertEqual(f1.read(), f2.read())
            x = cg.ler_wav(os.path.join(tmp, "a", "impacto", "bonk_1.wav"), canais=2)
            self.assertGreater(len(x), 1000)
            self.assertLessEqual(max(abs(v) for v in x), 0.9)

    def test_variacoes_diferentes(self):
        import random
        a = gs.impacto_tombo(random.Random(1))
        b = gs.impacto_tombo(random.Random(2))
        self.assertNotEqual(a[:2000], b[:2000])


class TesteObs(unittest.TestCase):
    def test_autenticacao(self):
        segredo = base64.b64encode(hashlib.sha256(b"abc" + b"sal").digest())
        esperado = base64.b64encode(hashlib.sha256(segredo + b"des").digest()).decode()
        self.assertEqual(obs.autenticacao("abc", "sal", "des"), esperado)

    def test_quadro_mascarado(self):
        q = obs.quadro('{"op":1}')
        self.assertEqual(q[0], 0x81)
        n = q[1] & 0x7F
        self.assertTrue(q[1] & 0x80)
        mascara = q[2:6]
        texto = bytes(b ^ mascara[i % 4] for i, b in enumerate(q[6:6 + n]))
        self.assertEqual(texto, b'{"op":1}')


if __name__ == "__main__":
    unittest.main()
