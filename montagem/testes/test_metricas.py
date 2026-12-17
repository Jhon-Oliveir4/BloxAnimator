"""Testes do módulo de métricas e agenda (metricas/). Todos os números são inventados."""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import sys
import tempfile
import unittest
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RAIZ, "metricas"))
import agenda as AG  # noqa: E402
import analise as A  # noqa: E402
import dados as D  # noqa: E402
import relatorio as R  # noqa: E402
import rodar  # noqa: E402


def xlsx(caminho, linhas):
    """Planilha mínima (texto em linha, números como número)."""
    def cel(c, r, v):
        ref = chr(65 + c) + str(r)
        if isinstance(v, (int, float)):
            return f'<c r="{ref}"><v>{v}</v></c>'
        return f'<c r="{ref}" t="inlineStr"><is><t>{v}</t></is></c>'
    corpo = "".join(f'<row r="{i + 1}">' + "".join(cel(c, i + 1, v) for c, v in enumerate(l)) + "</row>"
                    for i, l in enumerate(linhas))
    with zipfile.ZipFile(caminho, "w") as z:
        z.writestr("xl/worksheets/sheet1.xml", '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                   f"<sheetData>{corpo}</sheetData></worksheet>")


class TesteDados(unittest.TestCase):
    def test_numeros(self):
        self.assertEqual(D.numero("1.234", inteiro=True), 1234)
        self.assertEqual(D.numero("1,234", inteiro=True), 1234)
        self.assertEqual(D.numero("12,5"), 12.5)
        self.assertEqual(D.numero("1.234,5"), 1234.5)
        self.assertEqual(D.numero("1,2 mil", inteiro=True), 1200)
        self.assertEqual(D.numero("3.4K", inteiro=True), 3400)
        self.assertIsNone(D.numero("—"))
        self.assertEqual(D.segundos("0:00:14"), 14)
        self.assertEqual(D.data("2026-12-01 18:30"), dt.datetime(2026, 12, 1, 18, 30))

    def test_csv_em_portugues_com_total(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "yt.csv")
            with open(p, "w", encoding="utf-8-sig") as fh:
                fh.write("Conteúdo;Título do vídeo;Visualizações;Ficaram para assistir (%);Inscritos;Coluna estranha\n")
                fh.write("Total;;10.000;;50;x\n")
                fh.write("abc123;When Mom finds the cookies;8.500;72,5;40;y\n")
            videos, ignoradas = D.ler_planilha(p, "youtube", D.carregar_apelidos())
            self.assertEqual(len(videos), 1)
            self.assertEqual(videos[0]["visualizacoes"], 8500)
            self.assertEqual(videos[0]["ficou_pct"], 72.5)
            self.assertEqual(videos[0]["seguidores"], 40)
            self.assertIn("Coluna estranha", ignoradas)

    def test_xlsx_em_ingles(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "tt.xlsx")
            xlsx(p, [["TikTok analytics"], ["Video title", "Video views", "Average watch time", "New followers"],
                     ["POV: you broke the vase", 12000, "0:00:11", 30]])
            videos, _ = D.ler_planilha(p, "tiktok", D.carregar_apelidos())
            self.assertEqual(videos[0]["titulo"], "POV: you broke the vase")
            self.assertEqual(videos[0]["tempo_medio_s"], 11)
            self.assertEqual(videos[0]["seguidores"], 30)


class TesteCaracteristicas(unittest.TestCase):
    def test_formulas(self):
        self.assertEqual(A.formula_do_titulo("POV: you broke mom's vase"), "POV")
        self.assertEqual(A.formula_do_titulo("Grandpa at the beach be like"), "… be like")
        self.assertEqual(A.formula_do_titulo("When Dad loses the remote"), "When …")
        self.assertEqual(A.formula_do_titulo("Grandma now vs before"), "antes × agora")
        self.assertEqual(A.formula_do_titulo("3:33"), "curto (até 3 palavras)")

    def test_hashtags_e_papel(self):
        c = A.caracteristicas("When Mom finds out #roblox #funny", quando=dt.datetime(2026, 12, 5, 20, 0))
        self.assertEqual(c["hashtags"], ["#roblox", "#funny"])
        self.assertEqual(c["papel_no_titulo"], "com papel")
        self.assertEqual(c["horario"], "19h–21h")
        self.assertEqual(c["dia"], "sábado")


def montar_projeto(tmp: str, feito_para_criancas: bool = False) -> None:
    """Projeto fictício: 12 episódios publicados no YouTube + 4 prontos para a agenda."""
    os.makedirs(os.path.join(tmp, "metricas", "entrada", "youtube"))
    os.makedirs(os.path.join(tmp, "episodios"))
    for nome in ("colunas.json", "referencias.json"):
        shutil.copy(os.path.join(RAIZ, "metricas", nome), os.path.join(tmp, "metricas"))
    with open(os.path.join(RAIZ, "metricas", "plano.json"), encoding="utf8") as fh:
        plano = json.load(fh)
    plano["plataformas"]["youtube"]["feito_para_criancas"] = feito_para_criancas
    plano["dias"] = 2
    with open(os.path.join(tmp, "metricas", "plano.json"), "w", encoding="utf8") as fh:
        json.dump(plano, fh)
    publicados, linhas = [], ["Content,Video title,Video publish time,Views,Stayed to watch (%),Average percentage viewed (%),Subscribers,Shares"]
    for i in range(12):
        ep = f"EP{101 + i}"
        pov = i % 2 == 0
        titulo = f"POV: you woke up Grandpa {i}" if pov else f"When Mom hears the vase {i}"
        hora = "20:00" if i % 3 else "12:30"
        quando = dt.datetime(2026, 11, 1 + i, int(hora[:2]), int(hora[3:]))
        with open(os.path.join(tmp, "episodios", f"{ep}.json"), "w", encoding="utf8") as fh:
            json.dump({"episodio": ep, "titulo": {"texto": titulo}, "elenco": {"Zuko": "Sala"},
                       "publicacao": {"titulos": [titulo], "molde": "POV" if pov else "Reações da família"},
                       "planos": [{"dur": 2, "eventos": [{"t": 0.1, "tipo": "som", "som": "impacto/bonk"}] if pov else []}]}, fh)
        publicados.append({"episodio": ep, "plataforma": "youtube", "video_id": f"vid{i}", "titulo": titulo,
                           "horario": quando.strftime("%Y-%m-%d %H:%M"), "hashtags": ["#roblox", "#robloxanimation"],
                           "teste": {"nome": "formula_titulo", "braco": "POV" if pov else "When …"}})
        views = 20000 if pov else 9000
        ficou = 78 if pov else 55
        linhas.append(f"vid{i},{titulo},\"{quando:%b %d, %Y}\",{views},{ficou},{85 if pov else 70},{60 if pov else 10},{40 if pov else 8}")
    with open(os.path.join(tmp, "metricas", "publicados.json"), "w", encoding="utf8") as fh:
        json.dump({"publicados": publicados}, fh)
    exp = os.path.join(tmp, "metricas", "entrada", "youtube", "export.csv")
    with open(exp, "w", encoding="utf8") as fh:
        fh.write("\n".join(linhas))
    t = dt.datetime(2026, 12, 14).timestamp()
    os.utime(exp, (t, t))
    for i in range(4):  # prontos para publicar
        ep = f"EP{201 + i}"
        with open(os.path.join(tmp, "episodios", f"{ep}.json"), "w", encoding="utf8") as fh:
            json.dump({"episodio": ep, "titulo": {"texto": "When Dad sits"},
                       "publicacao": {"titulos": [f"When Dad sits on it {i}", f"POV: Dad sits on it {i}"],
                                      "descricao": "Who did it?", "hashtags": ["#funny"], "pergunta": "Who is your favorite?"},
                       "formato": "meme", "planos": [{"dur": 2, "eventos": []}]}, fh)
        os.makedirs(os.path.join(tmp, "saida", ep))
        with open(os.path.join(tmp, "saida", ep, f"{ep}_final.mp4"), "wb") as fh:
            fh.write(b"video")


class TesteAnaliseEAgenda(unittest.TestCase):
    def test_analise_completa(self):
        with tempfile.TemporaryDirectory() as tmp:
            montar_projeto(tmp)
            res = A.analisar(tmp)
            self.assertEqual(len(res["videos"]), 12)
            self.assertEqual(sorted({v["visualizacoes"] for v in res["videos"]}), [9000, 20000])
            self.assertEqual(sorted({v["ficou_pct"] for v in res["videos"]}), [55, 78])
            formula = {r["valor"]: r for r in res["comparacoes"]["formula"]}
            self.assertGreater(formula["POV"]["nota_indice"], formula["When …"]["nota_indice"])
            gancho = {r["valor"] for r in res["comparacoes"]["gancho"]}
            self.assertIn("impacto logo de cara", gancho)
            teste = res["testes"][0]
            self.assertEqual(teste["vencedor"], "POV")
            mel = R.melhorias(res, {"ficou_pct": 70, "seguidores_por_mil": 2.0})
            areas = {m["area"] for m in mel}
            self.assertIn("Teste", areas)
            self.assertIn("Título", areas)

    def test_agenda_e_pastas(self):
        with tempfile.TemporaryDirectory() as tmp:
            montar_projeto(tmp)
            r = rodar.rodar(tmp, criar_pastas=True, inicio=dt.date(2026, 12, 15))
            envios = r["envios"]
            # 2 por dia x 2 dias = 4 episódios, cada um nas 3 plataformas
            self.assertEqual(len({e["episodio"] for e in envios}), 4)
            self.assertEqual(len(envios), 12)
            yt = [e for e in envios if e["plataforma"] == "youtube"]
            self.assertTrue(all(len(e["hashtags"]) <= 3 for e in yt))
            self.assertTrue(all(e["pergunta_fixada"] for e in envios))
            # o teste já tem vencedor nos dados: a agenda adota o POV e para de alternar, em todas as plataformas
            self.assertTrue(all(e["titulo"].startswith("POV") for e in envios))
            self.assertTrue(all(not e["teste"] for e in yt))
            dia1 = sorted(e["hora"] for e in yt if e["data"] == "2026-12-15")
            self.assertGreaterEqual(A_minutos(dia1[1]) - A_minutos(dia1[0]), 4 * 60)
            self.assertEqual(len(r["pastas"]), 12)
            pasta = r["pastas"][0]
            self.assertTrue(os.path.exists(os.path.join(pasta, "publicar.txt")))
            self.assertTrue(any(n.endswith(".mp4") for n in os.listdir(pasta)))
            with open(r["relatorio"], encoding="utf8") as fh:
                texto = fh.read()
            for secao in ("O que melhorar agora", "Leads", "Tendências", "Agenda de envios", "Referências"):
                self.assertIn(secao, texto)
            # registrar um envio tira o episódio daquela plataforma da próxima agenda
            item = AG.registrar_publicado(tmp, pasta, "novo1")
            r2 = rodar.rodar(tmp, inicio=dt.date(2026, 12, 15))
            self.assertNotIn((item["episodio"], item["plataforma"]), {(e["episodio"], e["plataforma"]) for e in r2["envios"]})

    def test_feito_para_criancas_tira_a_pergunta(self):
        with tempfile.TemporaryDirectory() as tmp:
            montar_projeto(tmp, feito_para_criancas=True)
            r = rodar.rodar(tmp, inicio=dt.date(2026, 12, 15))
            yt = [e for e in r["envios"] if e["plataforma"] == "youtube"]
            self.assertTrue(yt and all(e["pergunta_fixada"] is None for e in yt))

    def test_teste_alterna_sem_dados(self):
        res = {"comparacoes": {}, "testes": [], "hashtags": []}
        plano = {"testes": [{"nome": "formula_titulo", "plataforma": "youtube", "bracos": ["When …", "POV"]}]}
        ep = {"publicacao": {"titulos": ["When Dad sits", "POV: Dad sits"]}}
        cont = {}
        bracos = [AG.escolher_titulo(ep, "youtube", res, plano, cont)[2]["braco"] for _ in range(4)]
        self.assertEqual(bracos, ["When …", "POV", "When …", "POV"])

    def test_video_novo_fica_fora(self):
        v = {"plataforma": "youtube", "exportado_em": dt.datetime(2026, 12, 14, 12), "data": dt.datetime(2026, 12, 13, 20)}
        A.derivar(v)
        self.assertTrue(v["_jovem"])


def A_minutos(h):
    return int(h[:2]) * 60 + int(h[3:])


if __name__ == "__main__":
    unittest.main()
