"""Testes das ferramentas de pesquisa (checar_handle, autocompletar, catalogo_canal, concorrentes, validar_pais,
familias). Sem rede: dados sintéticos gravados numa pasta temporária.

  python -I scripts/testes/teste_pesquisa.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPTS)
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill

import autocompletar  # noqa: E402
import catalogo_canal  # noqa: E402
import checar_handle  # noqa: E402
import concorrentes  # noqa: E402
import familias  # noqa: E402
import validar_pais  # noqa: E402
from _comum import data_utc, ler_json  # noqa: E402

AGORA = data_utc("2026-12-01")


def ts(texto: str) -> int:
    return int(datetime.strptime(texto, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())


def gravar(caminho: str, obj: object) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)


def rodar(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, script), *args], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=120)


class Handle(unittest.TestCase):
    def test_regra_oficial(self) -> None:
        self.assertEqual(checar_handle.regra_oficial("@CanalExemplo"), [])
        self.assertEqual(checar_handle.regra_oficial("canal.exemplo_2"), [])
        self.assertEqual(checar_handle.regra_oficial("CanalÇãoÉ"), [])  # letras de outros idiomas são aceitas
        self.assertIn("tamanho fora de 3–30 caracteres", checar_handle.regra_oficial("ab"))
        self.assertIn("tamanho fora de 3–30 caracteres", checar_handle.regra_oficial("a" * 31))
        self.assertIn("começa ou termina com _ - . ·", checar_handle.regra_oficial("_abc"))
        self.assertIn("começa ou termina com _ - . ·", checar_handle.regra_oficial("abc."))
        self.assertIn("caractere não permitido", checar_handle.regra_oficial("a b c"))
        self.assertIn("parece URL", checar_handle.regra_oficial("meucanal.com"))
        self.assertIn("parece telefone", checar_handle.regra_oficial("+5511999998888"))

    def test_classificar(self) -> None:
        self.assertTrue(checar_handle.classificar(404).startswith("SEM CANAL AGORA"))
        self.assertEqual(checar_handle.classificar(200), "OCUPADO")
        self.assertTrue(checar_handle.classificar(302, "https://consent.youtube.com").startswith("INCONCLUSIVO"))
        self.assertTrue(checar_handle.classificar(429).startswith("INCONCLUSIVO"))
        self.assertTrue(checar_handle.classificar(0).startswith("INCONCLUSIVO"))


def dados_autocompletar() -> list[dict]:
    def d(semente: str, consulta: str, sugs: list[str], erro: str | None = None) -> dict:
        return {"mercado": "us:en", "fonte": "youtube", "semente": semente, "consulta": consulta, "url": "x",
                "sugestoes": sugs, "erro": erro}
    return [
        d("low light plants", "low light plants", ["low light plants", "low light plants ai",
                                                   "low light plants and watering"]),
        d("low light plants", "low light plants a", ["low light plants apartment"]),
        d("low light plants", "low light plants b", []),
        d("low light plants", "low light plants c", [], erro="HTTP 429"),
        d("watering plants", "watering plants", ["watering plants in sunlight", "watering plants tips"]),
    ]


class Autocompletar(unittest.TestCase):
    def test_ler_sugestoes(self) -> None:
        corpo = '["how to save a", ["how to save a dying plant", "how to save a plant from root rot"], [], {}]'
        self.assertEqual(autocompletar.ler_sugestoes(corpo),
                         ["how to save a dying plant", "how to save a plant from root rot"])
        with self.assertRaises(ValueError):
            autocompletar.ler_sugestoes('{"x": 1}')

    def test_consultas_e_url(self) -> None:
        self.assertEqual(len(autocompletar.consultas_da_semente("how to save a", True)), 27)
        self.assertEqual(autocompletar.consultas_da_semente("x", False), ["x"])
        url = autocompletar.url_sugestao("como salvar", "br", "pt-BR", True)
        self.assertIn("ds=yt", url)
        self.assertIn("gl=br", url)
        self.assertIn("q=como+salvar", url)
        self.assertNotIn("ds=yt", autocompletar.url_sugestao("x", "us", "en", False))

    def test_resto(self) -> None:
        self.assertEqual(autocompletar.resto("Indoor Plants for Low Light", "indoor plants"), "for low light")
        self.assertEqual(autocompletar.resto("low light indoor", "indoor plants"), "low light indoor")

    def test_leitura_por_semente(self) -> None:
        linhas = {x["semente"]: x for x in autocompletar.ler_por_semente(dados_autocompletar(), autocompletar.RX_IA)}
        u = linhas["low light plants"]
        self.assertEqual((u["consultas"], u["vazias"], u["erros"], u["unicas"]), (4, 1, 1, 4))
        self.assertEqual(u["pura"][0], "low light plants")
        self.assertEqual(u["ia"], ["low light plants ai"])
        self.assertEqual(autocompletar.ler_por_semente(dados_autocompletar(), None)[0]["ia"], [])

    def test_categoria_conta_so_depois_da_semente(self) -> None:
        """A categoria 'luz' não pode contar as sugestões só porque a semente tem 'light'."""
        cats = {"luz": r"light|sun", "rega": r"water"}
        cont = {c["categoria"]: c for c in autocompletar.contar_categorias(dados_autocompletar(), cats)}
        self.assertEqual(cont["luz"]["sugestoes_unicas"], 1)  # só "watering plants in sunlight" (depois da semente)
        self.assertEqual(cont["rega"]["sugestoes_unicas"], 1)  # "low light plants and watering"
        avisos = autocompletar.avisos_de_categoria(cats, ["low light plants", "watering plants"])
        self.assertEqual(len(avisos), 2)

    def test_cli_offline(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bruto = os.path.join(tmp, "bruto.json")
            gravar(bruto, {"coletado_inicio": "a", "coletado_fim": "b", "parametros": {"sem_alfabeto": False},
                           "dados": dados_autocompletar()})
            cats = os.path.join(tmp, "cats.json")
            gravar(cats, {"rega": "water"})
            r = rodar("autocompletar.py", "--offline", bruto, "--categorias", cats, "--saida", os.path.join(tmp, "s"))
            self.assertEqual(r.returncode, 0, r.stderr)
            for nome in ("autocomplete.csv", "por-semente.md", "por-semente.json", "contagem.csv"):
                self.assertTrue(os.path.isfile(os.path.join(tmp, "s", nome)), nome)
            self.assertIn("Proxy de popularidade", r.stdout)


def info(vid: str, data: str, views: int, dur: int, titulo: str, **extra: object) -> dict:
    return {"id": vid, "title": titulo, "upload_date": data.replace("-", ""), "timestamp": ts(data),
            "view_count": views, "duration": dur, "language": "es", "categories": ["People & Blogs"],
            "channel": "Canal Ref", "channel_id": "UC" + "r" * 22, "channel_follower_count": 1234, **extra}


class Catalogo(unittest.TestCase):
    def test_estatisticas_e_relatorio(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            infos = [info(f"v{i:02d}", f"2026-{7 + i // 10:02d}-{1 + i % 10:02d}", (i + 1) * 1000, 600 + i, f"Vídeo {i}")
                     for i in range(20)]
            infos[0]["formats"] = [{"acodec": "mp4a", "language": "es"}, {"acodec": "mp4a", "language": "en"}]
            for d in infos:
                gravar(os.path.join(tmp, "info", f"{d['id']}.info.json"), d)
            gravar(os.path.join(tmp, "flat_videos.json"), {"channel": "Canal Ref", "entries": [{"id": d["id"]}
                                                                                             for d in infos] + [{"id": "x"}]})
            carregados, flat, abas = catalogo_canal.carregar(tmp)
            self.assertEqual(len(carregados), 20)
            self.assertEqual(abas["videos"], 21)
            rows = [catalogo_canal.linha(d, AGORA) for d in carregados]
            e = catalogo_canal.estatisticas(rows, AGORA)
            self.assertEqual(e["n"], 20)
            self.assertEqual(e["soma_views"], sum((i + 1) * 1000 for i in range(20)))
            self.assertEqual(e["mediana"], 10_500)
            self.assertEqual(e["dublados"], 1)
            self.assertEqual(e["k_views_dia"], 10)
            r = rodar("catalogo_canal.py", "--offline", tmp, "--agora", "2026-12-01", "--saida", os.path.join(tmp, "s"))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Vieram 20 info.json de 21 vídeos listados", r.stdout)

    def test_mmss(self) -> None:
        self.assertEqual(catalogo_canal.mmss(125), "2:05")
        self.assertEqual(catalogo_canal.mmss(None), "—")


def listagem(canal: str, videos: list[tuple[int, str, int, str]], inscritos: int | None) -> dict:
    return {"channel": canal, "channel_follower_count": inscritos,
            "entries": [{"id": f"{canal}{i}", "view_count": v, "timestamp": ts(d), "duration": dur, "title": t}
                        for i, (v, d, dur, t) in enumerate(videos)]}


class Concorrentes(unittest.TestCase):
    def test_analisar_e_lift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            gravar(os.path.join(tmp, "A_videos.json"), listagem("A", [(1000, "2026-11-20", 600, "repotting guide one"),
                                                                       (50, "2026-11-10", 620, "plain guide two"),
                                                                       (60, "2026-08-01", 640, "plain guide three")], 5000))
            gravar(os.path.join(tmp, "A_shorts.json"), {"entries": [{"id": "s1"}, {"id": "s2"}]})
            gravar(os.path.join(tmp, "A_sobre.json"), {"pais": "Brazil", "entrou": "Nov 1, 2025", "erro": None})
            gravar(os.path.join(tmp, "B_videos.json"), listagem("B", [(200, "2026-11-25", 300, "outro video")], None))
            res, todos = concorrentes.analisar(tmp, AGORA, 12)
            self.assertEqual(res["A"]["videos"], 3)
            self.assertEqual(res["A"]["shorts"], 2)
            self.assertEqual(res["A"]["mediana"], 60)
            self.assertEqual(res["A"]["pais_sobre"], "Brazil")
            self.assertIsNone(res["B"]["inscritos"])
            self.assertEqual(len(todos), 4)
            r = rodar("concorrentes.py", "--offline", tmp, "--agora", "2026-12-01", "--saida", os.path.join(tmp, "s"))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Canais sem inscritos: 1 de 2", r.stdout)

    def test_lift_e_acentos(self) -> None:
        todos = [{"title": f"repotting guide {i}", "view_count": 1000} for i in range(4)] + \
                [{"title": f"plain guide {i}", "view_count": 10} for i in range(20)]
        limiar, palavras = concorrentes.lift(todos, set(concorrentes.STOP_BASE))
        self.assertEqual(limiar, 1000)
        self.assertEqual(palavras[0][0], "repotting")
        todos = [{"title": f"A história da jiboia {i}", "view_count": 1000} for i in range(4)] + \
                [{"title": f"vídeo comum {i}", "view_count": 10} for i in range(20)]
        _, padrao = concorrentes.lift(todos, set(concorrentes.STOP_BASE))
        self.assertNotIn("história", [w for w, _, _ in padrao])
        _, uni = concorrentes.lift(todos, set(concorrentes.STOP_BASE), rx=concorrentes.RX_PALAVRA_UNICODE)
        self.assertIn("história", [w for w, _, _ in uni])


class ValidarPais(unittest.TestCase):
    CFG = {"duracao_min_s": 480, "limiar_hit": 100_000, "limiar_canal": 50_000, "canal_pequeno": 15_000,
           "mercados": {"EUA": {"gl": "US", "hl": "en", "filtro_titulo": "plant", "consultas": ["q1", "q2"]}}}

    def _raw(self, tmp: str) -> str:
        raw = os.path.join(tmp, "raw")

        def e(i: str, v: int, dur: int, t: str, ch: str) -> dict:
            return {"id": i, "view_count": v, "duration": dur, "title": t, "channel": ch, "channel_id": "UC" + ch * 22,
                    "channel_url": f"https://www.youtube.com/channel/UC{ch * 22}"}
        gravar(os.path.join(raw, "eua__q1.json"), {"_mercado": "EUA", "_consulta": "q1", "entries": [
            e("a", 200_000, 600, "Plant care", "X"), e("b", 30_000, 900, "plant tips", "Y"),
            e("c", 500_000, 120, "plant short", "Z"), e("d", 90_000, 700, "cooking", "W")]})
        gravar(os.path.join(raw, "eua__q2.json"), {"_mercado": "EUA", "_consulta": "q2", "entries": [
            e("a", 200_000, 600, "Plant care", "X"), e("f", 120_000, 610, "Plants indoors", "Y")]})
        return raw

    def test_agregar_e_por_consulta(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            raw = self._raw(tmp)
            res, canais = validar_pais.agregar(self.CFG, raw)
            o = res["EUA"]
            self.assertEqual(o["videos_relevantes_longos"], 3)  # a (deduplicado), b, f; c é curto; d fora do filtro
            self.assertEqual(o["n_hit"], 2)
            self.assertEqual(o["canais_distintos_com_hit"], 2)
            self.assertEqual(len(canais), 2)  # X e Y passam de 50 mil
            q = {x["consulta"]: x for x in validar_pais.por_consulta(self.CFG, raw)}
            self.assertEqual((q["q1"]["resultados"], q["q1"]["longos_relevantes"], q["q1"]["hits"]), (4, 2, 1))
            self.assertEqual(q["q2"]["canais_com_hit"], 2)

    def test_cli_offline_conta_sem_inscritos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            raw = self._raw(tmp)
            cfg = os.path.join(tmp, "cfg.json")
            gravar(cfg, self.CFG)
            insc = os.path.join(tmp, "insc.json")
            gravar(insc, {"UC" + "X" * 22: {"subs": 9000}})
            r = rodar("validar_pais.py", "--config", cfg, "--offline", raw, "--inscritos", insc,
                      "--saida", os.path.join(tmp, "s"))
            self.assertEqual(r.returncode, 0, r.stderr)
            res = ler_json(os.path.join(tmp, "s", "resumo_buscas.json"))
            self.assertEqual(res["EUA"]["canais_sem_inscritos"], 1)
            self.assertEqual(res["EUA"]["pequenos_com_hit"][0][0], "X")
            self.assertIn("Por consulta", r.stdout)

    def test_troca_titulo_original(self) -> None:
        from unittest import mock
        es = [{"id": "a", "title": "Houseplant Course 2026 | FREE"}, {"id": "b", "title": "Same"}, {"id": "c", "title": "X"}]
        originais = {"a": "Curso de Plantas 2026 | GRÁTIS", "b": "Same", "c": None}
        with mock.patch.object(validar_pais, "titulo_original", side_effect=lambda i: originais[i]):
            self.assertEqual(validar_pais.trocar_por_originais(es, fios=1), 1)
        self.assertEqual(es[0], {"id": "a", "title": "Curso de Plantas 2026 | GRÁTIS",
                                 "title_api": "Houseplant Course 2026 | FREE"})
        self.assertEqual(es[2], {"id": "c", "title": "X"})

    def test_url_busca(self) -> None:
        url = validar_pais.url_busca("indoor plants", "GB", "en-GB", True)
        self.assertIn("search_query=indoor+plants", url)
        self.assertIn("sp=EgIIBQ%3D%3D", url)
        self.assertTrue(url.endswith("&gl=GB&hl=en-GB"))


class Familias(unittest.TestCase):
    def test_familias_e_dominante(self) -> None:
        videos = [{"title": "Repotting guide 2019", "view_count": 100, "ch": "A"},
                  {"title": "Watering guide 2021", "view_count": 300, "ch": "B"},
                  {"title": "Repotting tools", "view_count": 50, "ch": "A"},
                  {"title": "Soil basics", "view_count": 50, "ch": "A"}]
        r = {x["familia"]: x for x in familias.familias(videos, {"vaso": "repotting|watering", "ano": r"\b20[12]\d\b",
                                                                "nada": "zzz"})}
        self.assertEqual((r["vaso"]["n"], r["vaso"]["mediana"], r["vaso"]["max"]), (3, 100, 300))
        self.assertEqual(r["vaso"]["canais"], {"A": 2, "B": 1})
        self.assertEqual(r["vaso"]["mediana_sem_dominante"], 300)
        self.assertEqual(r["ano"]["n"], 2)
        self.assertEqual(r["nada"]["n"], 0)

    def test_cli_com_excluir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            gravar(os.path.join(tmp, "raw", "A_videos.json"), listagem("A", [(100, "2026-11-01", 600, "plant care")], 1))
            gravar(os.path.join(tmp, "raw", "Geral_videos.json"), listagem("Geral", [(9, "2026-11-01", 600, "x")], 1))
            fam = os.path.join(tmp, "f.json")
            gravar(fam, {"cuidado": "care"})
            r = rodar("familias.py", "--dados", os.path.join(tmp, "raw"), "--familias", fam, "--excluir", "Geral",
                      "--saida", os.path.join(tmp, "s"))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Excluídos por nome de arquivo: Geral", r.stdout)
            self.assertIn("1 canais", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
