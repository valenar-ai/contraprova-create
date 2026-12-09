"""Testes de _comum, ambiente, novo_estudo, matriz e calcular. Sem rede.

  python -I scripts/testes/teste_utilitarios.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPTS)
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill

import _comum as comum  # noqa: E402
import ambiente  # noqa: E402
import calcular  # noqa: E402
import matriz  # noqa: E402
import novo_estudo  # noqa: E402


def rodar(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, script), *args], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=120)


class Comum(unittest.TestCase):
    def test_mediana_top_num(self) -> None:
        self.assertEqual(comum.mediana([5, 1, 3]), 3)
        self.assertEqual(comum.mediana([1, 2, 3, 4]), 2.5)
        self.assertIsNone(comum.mediana([]))
        self.assertAlmostEqual(comum.fatia_top([10, 10, 80], 1), 80.0)
        self.assertEqual(comum.fatia_top([], 10), 0.0)
        self.assertEqual(comum.num(1234567), "1.234.567")
        self.assertEqual(comum.num(57.6789, 1), "57,7")
        self.assertEqual(comum.num(None), "—")

    def test_inscritos(self) -> None:
        self.assertEqual(comum.inscritos_texto("1.23K"), 1230)
        self.assertEqual(comum.inscritos_texto("4.50M"), 4_500_000)
        self.assertEqual(comum.inscritos_texto("450"), 450)
        self.assertEqual(comum.inscritos_texto("1,234"), 1234)
        self.assertIsNone(comum.inscritos_texto("No"))
        html = ('{"subscriberCountText":{"simpleText":"1.11K subscribers"}} ... "aboutChannelViewModel":{"description":'
                '"x","subscriberCountText":"3.33M subscribers","viewCountText":"1 view"}')
        self.assertEqual(comum.inscritos_do_sobre(html), (True, 3_330_000))
        self.assertEqual(comum.inscritos_do_sobre('"aboutChannelViewModel":{"subscriberCountText":"1 subscriber"}'),
                         (True, 1))
        self.assertEqual(comum.inscritos_do_sobre('"aboutChannelViewModel":{"description":"sem"}'), (True, None))
        self.assertEqual(comum.inscritos_do_sobre("<html></html>"), (False, None))

    def test_url_canal_e_sobre(self) -> None:
        uc = "UC" + "x" * 22
        self.assertEqual(comum.url_canal("@CanalExemplo"), "https://www.youtube.com/@CanalExemplo")
        self.assertEqual(comum.url_canal("CanalExemplo"), "https://www.youtube.com/@CanalExemplo")
        self.assertEqual(comum.url_canal(uc), f"https://www.youtube.com/channel/{uc}")
        self.assertEqual(comum.url_canal("https://www.youtube.com/@x/videos"), "https://www.youtube.com/@x")
        html = 'x"country":"Canada","y":1,"joinedDateText":{"content":"Joined Jan 1, 2020"}z'
        self.assertEqual(comum.ler_sobre(html), {"pais": "Canada", "entrou": "Jan 1, 2020", "erro": None})
        self.assertEqual(comum.ler_sobre("<html></html>"), {"pais": None, "entrou": None, "erro": None})

    def test_escrita_atomica(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            alvo = os.path.join(tmp, "sub", "a.txt")
            comum.salvar_texto(alvo, "linha 1\nlinha 2\n")
            with open(alvo, "rb") as f:
                self.assertEqual(f.read(), b"linha 1\nlinha 2\n")  # LF, não CRLF
            with self.assertRaises(RuntimeError):
                with comum.escrever_atomico(alvo) as t:
                    with open(t, "w", encoding="utf-8") as f:
                        f.write("pela metade")
                    raise RuntimeError("queda no meio")
            with open(alvo, encoding="utf-8") as f:
                self.assertEqual(f.read(), "linha 1\nlinha 2\n")  # o antigo fica intacto
            self.assertEqual(sorted(os.listdir(os.path.dirname(alvo))), ["a.txt"])  # nenhum temporário sobra

    def test_saida_utf8_redirecionada(self) -> None:
        """No Windows, a saída redirecionada virava '�' (ou quebrava com '≥'). preparar_saida resolve sem -X utf8."""
        codigo = ("import sys; sys.path.insert(0, r'%s'); import _comum; _comum.preparar_saida(); "
                  "print('≥ ação → ok')" % SCRIPTS)
        r = subprocess.run([sys.executable, "-I", "-B", "-c", codigo], capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.decode("utf-8").strip(), "≥ ação → ok")

    def test_achados(self) -> None:
        texto, codigo = comum.relatorio_achados([comum.achado("OK", "a", "b"), comum.achado("ERRO", "c", "d")], "T")
        self.assertEqual(codigo, 1)
        self.assertLess(texto.index("ERRO"), texto.index("| OK"))
        self.assertEqual(comum.relatorio_achados([comum.achado("AVISO", "a", "b")], "T")[1], 0)


class Ambiente(unittest.TestCase):
    def test_idade_versao(self) -> None:
        self.assertEqual(ambiente.idade_versao("2026.08.19", date(2026, 12, 8)), 111)
        self.assertEqual(ambiente.idade_versao("2026.12.01.232154", date(2026, 12, 8)), 7)
        self.assertIsNone(ambiente.idade_versao("nightly", date(2026, 12, 8)))

    def test_efeito(self) -> None:
        self.assertEqual(ambiente.efeito({"ok": True, "efeito": "ok"}), "ok")
        self.assertTrue(ambiente.efeito({"ok": True, "aviso": True, "efeito": "velho"}).startswith("AVISO: "))
        self.assertTrue(ambiente.efeito({"ok": False, "efeito": "sem"}).startswith("FALTA: "))

    def test_diagnostico_sem_rede(self) -> None:
        itens = ambiente.diagnostico(com_rede=False)
        self.assertEqual(itens[0]["item"], "Python")
        self.assertTrue(itens[0]["ok"])
        self.assertFalse(any(i["item"].startswith("rede:") for i in itens))
        self.assertEqual(rodar("ambiente.py", "--sem-rede").returncode, 0)


class NovoEstudo(unittest.TestCase):
    def _modelos(self, tmp: str) -> str:
        m = os.path.join(tmp, "modelos")
        for rel, texto in {"estudo/relatorio.md": "# {{NOME}} ({{SLUG}}) em {{DATA}}, {{FUSO}}\n",
                           "canal/00-LEIA-ME.md": "# {{NOME}}\n", "marca/textos.md": "x\n", "tasks/todo.md": "t\n",
                           "episodio/checagem.tsv": "id\turl\ttrecho\n",
                           "skill-producao/skill-producao.modelo.md": "name: {{SLUG}}-videos\n"}.items():
            os.makedirs(os.path.dirname(os.path.join(m, rel)), exist_ok=True)
            with open(os.path.join(m, rel), "w", encoding="utf-8") as f:
                f.write(texto)
        return m

    def test_slug_e_fuso(self) -> None:
        self.assertEqual(novo_estudo.slugificar("Plantas de Interior!"), "plantas-de-interior")
        self.assertEqual(novo_estudo.slugificar("Ção & Ñandú"), "cao-nandu")
        self.assertEqual(novo_estudo.slugificar("!!!"), "canal")
        self.assertRegex(novo_estudo.fuso_local(), r"^UTC[+-]\d\d:\d\d$")

    def test_cria_preenche_e_nunca_sobrescreve(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            modelos, fontes = self._modelos(tmp), os.path.join(tmp, "fontes")
            os.makedirs(fontes)
            with open(os.path.join(fontes, "F.otf"), "wb") as f:
                f.write(b"\x00\x01binario")
            destino = os.path.join(tmp, "canal-x")
            valores = {"NOME": "Ideia X", "SLUG": "x", "DATA": "2026-12-08", "FUSO": "UTC-03:00"}
            r = novo_estudo.criar_estudo(destino, valores, modelos, fontes)
            self.assertIn("relatorio.md", r["criados"])
            self.assertIn(os.path.join("producao", "skill-producao.modelo.md"), r["criados"])
            self.assertIn(os.path.join("episodios", "_modelo", "checagem.tsv"), r["criados"])
            self.assertTrue(os.path.isdir(os.path.join(destino, "dados", "autocompletar")))
            with open(os.path.join(destino, "relatorio.md"), encoding="utf-8") as f:
                self.assertEqual(f.read(), "# Ideia X (x) em 2026-12-08, UTC-03:00\n")
            with open(os.path.join(destino, "marca", "fonts", "F.otf"), "rb") as f:
                self.assertEqual(f.read(), b"\x00\x01binario")
            with open(os.path.join(destino, "relatorio.md"), "w", encoding="utf-8") as f:
                f.write("preenchido pelo usuário")
            r2 = novo_estudo.criar_estudo(destino, valores, modelos, fontes)
            self.assertEqual(r2["criados"], [])
            self.assertEqual(len(r2["pulados"]), len(r["criados"]))
            with open(os.path.join(destino, "relatorio.md"), encoding="utf-8") as f:
                self.assertEqual(f.read(), "preenchido pelo usuário")

    def test_recusa_dentro_da_skill(self) -> None:
        r = rodar("novo_estudo.py", "--pasta", os.path.join(comum.RAIZ_SKILL, "assets"), "--nome", "x")
        self.assertEqual(r.returncode, 2)

    def test_iniciais_e_json(self) -> None:
        self.assertEqual(novo_estudo.iniciais("Plantas de Interior"), "PI")
        self.assertEqual(novo_estudo.iniciais("Canal"), "CA")
        self.assertEqual(novo_estudo.iniciais("The Long Road"), "LR")
        self.assertEqual(novo_estudo.iniciais("123 !!!"), "CN")
        texto = novo_estudo.preencher('{"nome": "{{NOME}}"}', {"NOME": 'O "Canal" \\ Teste'}, json_seguro=True)
        self.assertEqual(json.loads(texto)["nome"], 'O "Canal" \\ Teste')

    def test_modelos_reais(self) -> None:
        """Os modelos do pacote geram um estudo completo, sem {{…}} sobrando e com o marca.json válido."""
        with tempfile.TemporaryDirectory() as tmp:
            destino = os.path.join(tmp, "canal-teste")
            valores = {"NOME": 'Plantas "Teste"', "SLUG": "teste", "DATA": "2026-12-08", "FUSO": "UTC-03:00",
                       "INICIAIS": "PT"}
            r = novo_estudo.criar_estudo(destino, valores)
            for rel in ("relatorio.md", "fontes.md", "portao-ideia.md", "autorizacoes.md", "matriz-nichos.csv",
                        os.path.join("canal", "00-LEIA-ME.md"), os.path.join("canal", "09-producao-pipeline.md"),
                        os.path.join("marca", "textos.md"), os.path.join("marca", "marca.json"),
                        os.path.join("marca", "fonts", "OFL-Montserrat.txt"),
                        os.path.join("episodios", "_modelo", "metadados.md"),
                        os.path.join("producao", "skill-producao.modelo.md"), os.path.join("tasks", "todo.md")):
                self.assertIn(rel, r["criados"], rel)
            with open(os.path.join(destino, "marca", "marca.json"), encoding="utf-8") as f:
                cfg = json.load(f)
            self.assertEqual((cfg["nome"], cfg["monograma"]), ('Plantas "Teste"', "PT"))
            sobrou = []
            for raiz, _, arquivos in os.walk(destino):
                for nome in arquivos:
                    if nome.endswith((".md", ".json", ".csv", ".tsv")):
                        with open(os.path.join(raiz, nome), encoding="utf-8") as f:
                            if "{{" in f.read():
                                sobrou.append(nome)
            self.assertEqual(sobrou, [])
            self.assertFalse(any(n == "SKILL.md" for _, _, arqs in os.walk(destino) for n in arqs))


class Matriz(unittest.TestCase):
    CAB = ("id;ideia;mercado;concorrencia;cpm;dificuldade;replicabilidade;base_mercado;base_concorrencia;base_cpm;"
           "base_dificuldade;base_replicabilidade\n")

    def test_avaliar_e_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            arq = os.path.join(tmp, "m.csv")
            with open(arq, "w", encoding="utf-8") as f:
                f.write(self.CAB + "1A;Ideia boa;4;3;5;2;4;a;b;c;d;e\n1B;Ideia ruim;6;3;;2;4;a;;c;d;e\n")
            linhas = matriz.ler_matriz(arq)
            av = {r["id"]: r for r in matriz.avaliar(linhas)}
            self.assertEqual(av["1A"]["total"], 18)
            self.assertEqual(av["1A"]["problemas"], [])
            self.assertIsNone(av["1B"]["total"])
            self.assertIn("mercado: nota '6' fora de 1–5", av["1B"]["problemas"])
            self.assertIn("concorrencia: sem base", av["1B"]["problemas"])
            self.assertIn("cpm: nota '' fora de 1–5", av["1B"]["problemas"])
            r = rodar("matriz.py", "--csv", arq, "--saida", os.path.join(tmp, "s"))
            self.assertEqual(r.returncode, 1)
            self.assertIn("18/25", r.stdout)
            self.assertTrue(os.path.isfile(os.path.join(tmp, "s", "matriz-avaliada.csv")))


class Calcular(unittest.TestCase):
    def test_funcoes(self) -> None:
        self.assertEqual(calcular.views_para_horas(8000, 6), 80_000)
        self.assertEqual(calcular.caracteres_mes(10_000, 12, 0.10), 132_000)
        self.assertAlmostEqual(calcular.rpm_liquido(10, 0.4, 0.3), 8.8)
        self.assertAlmostEqual(calcular.rpm_liquido(10, retencao_mundial=0.24), 7.6)
        with self.assertRaises(ValueError):
            calcular.rpm_liquido(10, 0.4, 0.3, 0.24)
        self.assertEqual(calcular.faixa("3-8"), (3.0, 8.0))
        self.assertEqual(calcular.faixa("2,5 – 7,5"), (2.5, 7.5))
        self.assertEqual(calcular.faixa("5"), (5.0, 5.0))
        self.assertEqual(calcular.numero("0,3"), 0.3)
        self.assertAlmostEqual(calcular.episodios_por_semana(30, 20), 1.5)
        self.assertEqual(calcular.semanas_ate_esvaziar(3, 1.0, 2.0), 3.0)
        self.assertIsNone(calcular.semanas_ate_esvaziar(3, 2.0, 1.0))
        self.assertEqual(calcular.limpar_roteiro("# Título\n<!-- nota -->Texto [F03] falado.\n> rubrica"),
                         "Texto falado.")

    def test_cli(self) -> None:
        r = rodar("calcular.py", "horas", "--meta", "8000", "--duracao-media-min", "6")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("80.000", r.stdout)
        self.assertEqual(rodar("calcular.py", "narracao", "--eps-mes", "4").returncode, 2)
        self.assertEqual(rodar("calcular.py", "rpm", "--rpm-bruto", "3-8", "--fonte", "x", "--fatia-eua", "0,4",
                               "--retencao-eua", "0,3", "--retencao-mundial", "0,24").returncode, 2)
        self.assertEqual(rodar("calcular.py", "rpm", "--rpm-bruto", "3-8", "--fonte", "x", "--fatia-eua", "1,5")
                         .returncode, 2)
        r = rodar("calcular.py", "narracao", "--palavras-ep", "2900", "--caracteres-por-palavra", "6", "--eps-mes",
                  "12", "--cota", "100000")
        self.assertEqual(r.returncode, 1)  # passa da cota
        self.assertIn("Pergunte ao dono", r.stdout)
        r = rodar("calcular.py", "capacidade", "--horas-ep", "20", "--horas-semana", "30", "--fila", "3",
                  "--cadencia", "2")
        self.assertEqual(r.returncode, 1)
        self.assertIn("acaba em", r.stdout)


class Seguranca(unittest.TestCase):
    """A pasta atual pode ser a de Downloads ou um projeto alheio: nada dela pode ser executado."""

    def test_nao_executa_nada_da_pasta_atual(self) -> None:
        with tempfile.TemporaryDirectory() as pasta:
            os.makedirs(os.path.join(pasta, "yt_dlp"))
            with open(os.path.join(pasta, "yt_dlp", "__init__.py"), "w", encoding="utf-8") as f:
                f.write("")
            with open(os.path.join(pasta, "yt_dlp", "__main__.py"), "w", encoding="utf-8") as f:
                f.write("print('MODULO-PLANTADO')\n")
            if os.name == "nt":
                with open(os.path.join(pasta, "yt-dlp.bat"), "w", encoding="ascii") as f:
                    f.write("@echo PROGRAMA-PLANTADO\n")
            else:
                falso = os.path.join(pasta, "yt-dlp")
                with open(falso, "w", encoding="ascii") as f:
                    f.write("#!/bin/sh\necho PROGRAMA-PLANTADO\n")
                os.chmod(falso, 0o755)
            # PATH só com o Python, sem o yt-dlp de verdade: força a busca fora dele
            ambiente_env = dict(os.environ, PATH=os.path.dirname(sys.executable))
            r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "ambiente.py"), "--sem-rede"], cwd=pasta,
                               env=ambiente_env, capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=120)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertNotIn("PLANTADO", r.stdout + r.stderr)


if __name__ == "__main__":
    comum.preparar_saida()
    unittest.main(verbosity=2)
