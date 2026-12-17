import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "metricas"))
sys.path.insert(0, str(ROOT / "montagem"))
import agenda
import editorial
import radar
import compilar_episodio as ce


class Fabrica(unittest.TestCase):
    def test_identidade_padrao(self):
        estilo = json.loads((ROOT / "montagem/estilo.json").read_bytes())
        visual = estilo["identidade"]
        self.assertEqual(visual["id"], "TREINO-v1")
        for chave in ("guia", "referencia"):
            self.assertTrue((ROOT / visual[chave]).is_file())
        with tempfile.TemporaryDirectory() as pasta:
            comp, destino = ce.compilar_arquivo(str(ROOT / "episodios/DEMO.json"), None, True, pasta)
            self.assertEqual(comp["identidade"], visual)
            self.assertIn(visual["id"], (Path(destino) / "DEMO.luau").read_text(encoding="utf8"))

    def test_limites(self):
        for segundos, ok in [(60.99, False), (61, True), (180, True), (181, False)]:
            self.assertEqual(not list(editorial.erros({}, segundos)), ok)
        self.assertFalse(list(editorial.erros({"destinos": ["tiktok"]}, 3600)))
        self.assertTrue(list(editorial.erros({"destinos": ["tiktok"]}, 3601)))
        for tipo in ("meme", "divulgacao", "teste"):
            self.assertFalse(list(editorial.erros({"formato": tipo}, 12)))

    def test_compilacao(self):
        with tempfile.TemporaryDirectory() as pasta:
            comp, _ = ce.compilar_arquivo(str(ROOT / "episodios/TREINO.json"), None, True, pasta)
            self.assertFalse(comp["erros"])
            self.assertEqual(comp["duracao"], 11.2)
            fonte = {"episodio":"LONGO", "planos":[{"camera":"Sala_Aberto","dur":2,
                     "eventos":[{"tipo":"anim","quem":"Bubba","anim":"parado","t":0}]}] * 31,
                     "elenco":{"Bubba":"Sala_Sofa"}, "titulo":{"texto":"Teste"}}
            arq = Path(pasta) / "LONGO.json"
            arq.write_text(json.dumps(fonte), encoding="utf8")
            comp, _ = ce.compilar_arquivo(str(arq), None, True, pasta)
            self.assertFalse(comp["erros"], comp["erros"])
            self.assertEqual(comp["duracao"], 62)
            self.assertTrue(any("enquadramento" in a for a in comp["avisos"]))

    def test_agenda(self):
        ep = {"publicacao":{"prioridade":1}, "_duracao":70}
        serie = dict(ep, serie="O Contador")
        eps = {"B":dict(serie, ordem=2), "C":dict(serie, ordem=1), "A":ep,
               "X":dict(ep, serie="Família Blitz"), "T":dict(ep, destinos=["tiktok"])}
        self.assertEqual(agenda.fila(".", eps, [], ["youtube"], False), ["C","A","B"])
        eps["C"].pop("publicacao")
        self.assertEqual(agenda.fila(".", eps, [], ["youtube"], False), ["A"])

    def test_velocidade(self):
        agora = dt.datetime.now(dt.timezone.utc)
        h = dt.timedelta(hours=1)
        self.assertNotIn("views_h", radar.sinal({agora:100}, agora))
        pontos = {agora:110, agora-h:70, agora-3*h:50}
        self.assertEqual(radar.sinal(pontos, agora)["views_h"], 40)
        self.assertTrue(radar.sinal(pontos, agora)["acelerando"])
        self.assertFalse(radar.sinal(pontos, agora+72*h))
        self.assertNotIn("views_h", radar.sinal({agora:10, agora-h:12}, agora))

    def test_coleta_e_prioridade(self):
        agora = dt.datetime.now(dt.timezone.utc)
        ideia = json.loads((ROOT / "metricas/ideias.json").read_bytes())[0]
        rival = dict(ideia, titulo="Outro", url="https://www.youtube.com/shorts/outro")
        registros = [dict(rede="youtube", url=ideia["url"], views=v,
                          em=(agora-dt.timedelta(hours=h)).isoformat())
                     for h, v in [(2, 10), (1, 15), (0, 30)]]
        registros.append(dict(registros[-1], url="https://youtube.com.invalid/"))
        avisos = []
        with tempfile.TemporaryDirectory() as pasta:
            arq = Path(pasta) / "observacoes.jsonl"
            arq.write_text("\n".join(map(json.dumps, registros)), encoding="utf8")
            grupos = radar.historico(arq, agora, avisos)
        self.assertEqual(len(avisos), 1)
        fila = radar.classificar([rival, ideia], grupos, {"videos":[]}, agora)
        self.assertEqual(fila[0]["url"], ideia["url"])
        self.assertGreater(fila[0]["prioridade"], fila[1]["prioridade"])

    def test_aprendizado(self):
        agora = dt.datetime.now(dt.timezone.utc)
        ideia = json.loads((ROOT / "metricas/ideias.json").read_bytes())[0]
        def nota(videos):
            return radar.classificar([ideia], {}, {"videos":videos}, agora)[0]["prioridade"]
        def video(gancho, valor):
            return dict(plataforma="youtube", _quando=agora-dt.timedelta(days=4), exportado_em=agora,
                        _jovem=False, _carac={"gancho":gancho}, nota=valor)
        amostra = [video(ideia["gancho"],80), video("pergunta",20)] * 3
        self.assertGreater(nota(amostra), nota([]))
        self.assertEqual(nota(amostra[:4]), nota([]))
        self.assertEqual(nota([dict(v,_jovem=True) for v in amostra]), nota([]))
