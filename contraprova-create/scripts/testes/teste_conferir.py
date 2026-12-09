"""Testes de conferir_textos, conferir_videos e conferir_fontes. Sem rede: o oEmbed é simulado e as fontes são
arquivos locais (file://) ou downloads simulados.

Uso (de qualquer pasta):
  python -I scripts/testes/teste_conferir.py
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Callable
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
import conferir_fontes  # noqa: E402
import conferir_textos  # noqa: E402
import conferir_videos  # noqa: E402

try:
    import fitz  # noqa: F401  (PyMuPDF; o teste de PDF só roda com ele)
    TEM_FITZ = True
except ImportError:
    TEM_FITZ = False

ID = "dQw4w9WgXcQ"
UC_A = "UC" + "a" * 22
UC_B = "UC" + "b" * 22


def escrever(caminho: str | Path, texto: str) -> str:
    """Grava um arquivo de teste em UTF-8 com LF e devolve o caminho."""
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)
    return str(caminho)


def rodar(main: Callable[[], int], argv: list[str]) -> tuple[int, str, str]:
    """Roda o main() de uma ferramenta com esses argumentos. Devolve (código de saída, stdout, stderr)."""
    saida, erro = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
        try:
            codigo = main()
        except SystemExit as e:  # argparse sai com 2 em erro de uso
            codigo = e.code if isinstance(e.code, int) else 1
    return codigo, saida.getvalue(), erro.getvalue()


def mensagens(achados: list[dict[str, str]], nivel: str) -> list[str]:
    return [a["mensagem"] for a in achados if a["nivel"] == nivel]


def niveis(achados: list[dict[str, str]]) -> set[str]:
    return {a["nivel"] for a in achados}


def tem(achados: list[dict[str, str]], nivel: str, pedaco: str) -> bool:
    return any(pedaco in m for m in mensagens(achados, nivel))


# ================================================================================================ conferir_textos

class TesteSegundos(unittest.TestCase):
    def teste_formatos_validos(self) -> None:
        self.assertEqual(conferir_textos.segundos("1:02:03"), 3723)
        self.assertEqual(conferir_textos.segundos("12:34"), 754)
        self.assertEqual(conferir_textos.segundos("0:05"), 5)
        self.assertEqual(conferir_textos.segundos("00:00"), 0)
        self.assertEqual(conferir_textos.segundos(" 01:00:00 "), 3600)

    def teste_formatos_invalidos(self) -> None:
        for texto in ("", "5", "1:2", "12:60", "1:60:00", "abc", "-1:00", "1:02:03:04", "12.34", "1:2:3"):
            with self.subTest(texto=texto), self.assertRaises(ValueError):
                conferir_textos.segundos(texto)


class TesteCapitulos(unittest.TestCase):
    def _erros(self, caps: list[tuple[int, str]], duracao: int | None = None) -> list[str]:
        return mensagens(conferir_textos.conferir_capitulos(caps, duracao), "ERRO")

    def teste_leitura_das_linhas(self) -> None:
        descricao = ("Sobre o vídeo.\n"
                     "00:00 Abertura\n"
                     "01:15 - Parte 1\n"
                     "2:30 \u2013 Parte dois\n"
                     "3:45 \u2014 Parte três\n"
                     "12:30: Meio\n"
                     "1:02:03 | Final\n"
                     "veja 03:00 aqui\n"
                     "  14:00 Recuado\n")
        self.assertEqual(conferir_textos.capitulos(descricao), [
            (0, "Abertura"), (75, "Parte 1"), (150, "Parte dois"), (225, "Parte três"), (750, "Meio"),
            (3723, "Final"), (840, "Recuado")])

    def teste_marca_impossivel_fica_de_fora(self) -> None:
        self.assertEqual(conferir_textos.capitulos("00:00 A\n0:75 B\n00:30 C"), [(0, "A"), (30, "C")])
        self.assertEqual(conferir_textos.capitulos("sem capítulos aqui"), [])

    def teste_capitulos_validos(self) -> None:
        achados = conferir_textos.conferir_capitulos([(0, "Abertura"), (60, "Meio"), (120, "Fim")], 600)
        self.assertNotIn("ERRO", niveis(achados))
        self.assertIn("capítulos são recurso avançado (exige canal com recursos avançados)",
                      mensagens(achados, "INFO"))
        self.assertIn("3 capítulos", mensagens(achados, "OK"))

    def teste_sem_00_00(self) -> None:
        erros = self._erros([(5, "a"), (20, "b"), (40, "c")])
        self.assertTrue(any("o 1º capítulo tem de começar em 00:00" in e for e in erros), erros)

    def teste_menos_de_3(self) -> None:
        erros = self._erros([(0, "a"), (20, "b")])
        self.assertTrue(any("pelo menos 3 capítulos" in e for e in erros), erros)

    def teste_fora_de_ordem(self) -> None:
        self.assertTrue(any("fora de ordem" in e for e in self._erros([(0, "a"), (30, "b"), (20, "c")])))
        self.assertTrue(any("fora de ordem" in e for e in self._erros([(0, "a"), (30, "b"), (30, "c")])))

    def teste_capitulo_com_menos_de_10_s(self) -> None:
        erros = self._erros([(0, "a"), (5, "b"), (30, "c")])
        self.assertTrue(any("capítulo com menos de 10 s: 'a'" in e for e in erros), erros)
        self.assertEqual(self._erros([(0, "a"), (10, "b"), (20, "c")]), [])  # 10 s exatos passam

    def teste_ultimo_capitulo_e_duracao(self) -> None:
        caps = [(0, "a"), (20, "b"), (55, "c")]
        self.assertTrue(any("o último capítulo tem menos de 10 s" in e for e in self._erros(caps, 60)))
        self.assertEqual(self._erros(caps, 65), [])  # 55 = 65 - 10: o último tem 10 s
        erros = self._erros(caps, 50)
        self.assertTrue(any("no fim do vídeo ou depois" in e for e in erros), erros)
        self.assertFalse(any("o último capítulo" in e for e in erros), erros)  # sem erro repetido
        self.assertTrue(any("no fim do vídeo ou depois" in e for e in self._erros(caps, 55)))
        self.assertEqual(self._erros(caps, None), [])

    def teste_numero_no_rotulo(self) -> None:
        achados = conferir_textos.conferir_capitulos([(0, "Intro"), (30, "Os 5 erros"), (60, "Fim")])
        self.assertIn("número no rótulo 'Os 5 erros': tem de bater com a narração e ter fonte",
                      mensagens(achados, "INFO"))
        self.assertIn("OK", niveis(achados))


class TesteTitulo(unittest.TestCase):
    def teste_100_e_101_caracteres(self) -> None:
        achados = conferir_textos.conferir_titulo("a" * 100)
        self.assertNotIn("ERRO", niveis(achados))
        self.assertEqual(mensagens(achados, "OK"), ["100 caracteres"])
        self.assertIn("101 caracteres (máx. 100)", mensagens(conferir_textos.conferir_titulo("a" * 101), "ERRO"))

    def teste_menor_e_maior(self) -> None:
        for titulo in ("Vídeo <novo>", "A > B"):
            with self.subTest(titulo=titulo):
                achados = conferir_textos.conferir_titulo(titulo)
                self.assertIn("< e > não são aceitos", mensagens(achados, "ERRO"))
                self.assertNotIn("OK", niveis(achados))

    def teste_caixa_alta(self) -> None:
        achados = conferir_textos.conferir_titulo("NUNCA faça ISSO")
        self.assertTrue(tem(achados, "AVISO", "recomendação desta skill: no máximo 1 palavra em CAIXA ALTA"))
        self.assertTrue(tem(achados, "AVISO", "(NUNCA, ISSO)"))
        self.assertFalse(mensagens(conferir_textos.conferir_titulo("NUNCA faça isso"), "AVISO"))
        self.assertTrue(mensagens(conferir_textos.conferir_titulo("\u201cNÃO\u201d, disse o GOVERNO!"), "AVISO"))
        # sigla de 2 letras e palavra com algarismo não contam
        self.assertFalse(mensagens(conferir_textos.conferir_titulo("EU e o COVID-19"), "AVISO"))

    def teste_numero_no_titulo(self) -> None:
        achados = conferir_textos.conferir_titulo("5 fatos sobre o sal")
        self.assertIn("número no título: confira a fonte e se o vídeo entrega", mensagens(achados, "INFO"))
        self.assertIn("OK", niveis(achados))  # INFO não tira o OK
        self.assertFalse(mensagens(conferir_textos.conferir_titulo("Fatos sobre o sal"), "INFO"))

    def teste_vazio_e_duas_linhas(self) -> None:
        self.assertEqual(mensagens(conferir_textos.conferir_titulo("  "), "ERRO"), ["título vazio"])
        self.assertTrue(tem(conferir_textos.conferir_titulo("Um\nDois"), "ERRO", "numa linha só"))


class TesteDescricao(unittest.TestCase):
    def teste_5000_e_5001_caracteres(self) -> None:
        achados = conferir_textos.conferir_descricao("a" * 5000)
        self.assertNotIn("ERRO", niveis(achados))
        self.assertIn("5.000 caracteres", mensagens(achados, "OK"))
        acima = conferir_textos.conferir_descricao("a" * 5001)
        self.assertIn("5.001 caracteres (máx. 5.000)", mensagens(acima, "ERRO"))

    def teste_menor_e_maior(self) -> None:
        self.assertIn("< e > não são aceitos", mensagens(conferir_textos.conferir_descricao("a <b> c"), "ERRO"))

    def teste_topo_numa_linha(self) -> None:
        infos = mensagens(conferir_textos.conferir_descricao("Linha um.\n\nLinha dois."), "INFO")
        self.assertIn("topo que aparece na busca: Linha um. Linha dois.", infos)
        longa = "x" * 149 + "yz" + "w" * 100
        topo = [m for m in mensagens(conferir_textos.conferir_descricao(longa), "INFO") if m.startswith("topo")]
        self.assertEqual(topo, ["topo que aparece na busca: " + "x" * 149 + "y\u2026"])

    def teste_hashtags(self) -> None:
        tres = "Texto #um #dois #tres"
        self.assertFalse(mensagens(conferir_textos.conferir_descricao(tres), "AVISO"))
        quatro = conferir_textos.conferir_descricao(tres + " #quatro")
        self.assertTrue(tem(quatro, "AVISO", "só até 3 aparecem acima do título; recomendação desta skill: no máximo 3"))
        muitas = conferir_textos.conferir_descricao(" ".join(f"#tag{i}" for i in range(61)))
        self.assertTrue(tem(muitas, "ERRO", "com mais de 60 hashtags o YouTube ignora todas"))
        self.assertFalse(mensagens(muitas, "AVISO"))
        sessenta = conferir_textos.conferir_descricao(" ".join(f"#tag{i}" for i in range(60)))
        self.assertFalse(mensagens(sessenta, "ERRO"))
        self.assertTrue(mensagens(sessenta, "AVISO"))
        # '#' colado numa palavra (C#, âncora de link) não é hashtag
        self.assertFalse(mensagens(conferir_textos.conferir_descricao("a#b c#d e#f g#h"), "AVISO"))

    def teste_link_e_recursos_avancados(self) -> None:
        texto = "Fonte: https://exemplo.org/estudo"
        self.assertTrue(tem(conferir_textos.conferir_descricao(texto, sem_avancados=True), "AVISO",
                            "link clicável na descrição é recurso avançado"))
        self.assertFalse(mensagens(conferir_textos.conferir_descricao(texto), "AVISO"))
        self.assertFalse(mensagens(conferir_textos.conferir_descricao("Fonte: exemplo.org/estudo", sem_avancados=True),
                                   "AVISO"))
        # "https://" citado como texto, sem endereço depois, não é link
        self.assertFalse(mensagens(conferir_textos.conferir_descricao("Fontes (endereço sem https:// por ora).",
                                                                      sem_avancados=True), "AVISO"))

    def teste_capitulos_na_descricao(self) -> None:
        texto = "Resumo.\n\n00:00 Abertura\n01:00 Meio\n02:00 Fim\n"
        achados = conferir_textos.conferir_descricao(texto, duracao_s=600)
        self.assertIn("3 capítulos", mensagens(achados, "OK"))
        self.assertIn(f"{len(texto)} caracteres", mensagens(achados, "OK"))
        self.assertTrue(tem(achados, "INFO", "capítulos são recurso avançado"))
        curtos = conferir_textos.conferir_descricao("00:00 A\n00:05 B\n", duracao_s=600)
        self.assertTrue(tem(curtos, "ERRO", "pelo menos 3 capítulos"))
        self.assertNotIn("OK", niveis(curtos))
        sem_avancados = conferir_textos.conferir_descricao(texto, sem_avancados=True)
        self.assertFalse(mensagens(sem_avancados, "AVISO"))  # capítulos sem recursos avançados: só o INFO
        self.assertTrue(tem(sem_avancados, "INFO", "capítulos são recurso avançado"))
        self.assertTrue(tem(conferir_textos.conferir_descricao("0:75 Intro"), "ERRO",
                            "marca de tempo impossível: '0:75 Intro'"))

    def teste_vazia(self) -> None:
        self.assertEqual(niveis(conferir_textos.conferir_descricao("")), {"AVISO"})


class TesteTags(unittest.TestCase):
    def teste_custo_pela_regra_da_api(self) -> None:
        self.assertEqual(conferir_textos.custo_tags(["a b", "c"]), 7)  # 3 + 2 (aspas) + 1 + 1 (separador)
        self.assertEqual(conferir_textos.custo_tags([]), 0)
        self.assertEqual(conferir_textos.custo_tags(["abc"]), 3)
        self.assertEqual(conferir_textos.custo_tags(["ab cd", "ef", "g h i"]), 7 + 2 + 7 + 2)

    def teste_limite_de_500(self) -> None:
        no_limite = ["x" * 249, "y" * 250]  # 249 + 250 + 1 separador = 500
        self.assertEqual(conferir_textos.custo_tags(no_limite), 500)
        self.assertFalse(mensagens(conferir_textos.conferir_tags(no_limite), "ERRO"))
        self.assertIn("501 caracteres pela regra da API (máx. 500)",
                      mensagens(conferir_textos.conferir_tags(["x" * 250, "y" * 250]), "ERRO"))
        # as aspas da tag com espaço decidem o limite: 498 + 2 = 500 passa; 499 + 2 = 501 não
        self.assertFalse(mensagens(conferir_textos.conferir_tags(["ab " + "c" * 495]), "ERRO"))
        self.assertTrue(mensagens(conferir_textos.conferir_tags(["ab " + "c" * 496]), "ERRO"))

    def teste_repetidas_e_quantidade(self) -> None:
        tags = [f"tag {i}" for i in range(11)] + ["Ciência", "ciência"]
        achados = conferir_textos.conferir_tags(tags)
        self.assertIn("tags repetidas (sem diferença de caixa): ciência", mensagens(achados, "AVISO"))
        self.assertNotIn("OK", niveis(achados))
        doze = [f"tag {i}" for i in range(12)]
        achados = conferir_textos.conferir_tags(doze)
        self.assertFalse(mensagens(achados, "INFO"))
        self.assertEqual(mensagens(achados, "OK"), [f"12 tags, custo {conferir_textos.custo_tags(doze)}"])
        self.assertIn("11 tags; a recomendação desta skill é de 12 a 20, específicas",
                      mensagens(conferir_textos.conferir_tags(doze[:11]), "INFO"))
        self.assertTrue(mensagens(conferir_textos.conferir_tags([f"t{i}" for i in range(21)]), "INFO"))

    def teste_separar_tags(self) -> None:
        self.assertEqual(conferir_textos.separar_tags("a, b\nc,, ,\n- d\n* e"), ["a", "b", "c", "d", "e"])
        self.assertEqual(conferir_textos.separar_tags("termo um,termo dois\r\n"), ["termo um", "termo dois"])
        self.assertEqual(conferir_textos.separar_tags(""), [])


class TesteTextosDoCanal(unittest.TestCase):
    def teste_descricao_do_canal(self) -> None:
        self.assertEqual(mensagens(conferir_textos.conferir_descricao_canal("a" * 1000), "INFO"), ["1.000 caracteres"])
        self.assertIn("1.001 caracteres (máx. 1.000)",
                      mensagens(conferir_textos.conferir_descricao_canal("a" * 1001), "ERRO"))
        self.assertEqual(niveis(conferir_textos.conferir_descricao_canal("  ")), {"AVISO"})

    def teste_palavras_chave(self) -> None:
        self.assertEqual(mensagens(conferir_textos.conferir_palavras_chave("a" * 500), "INFO"), ["500 caracteres"])
        self.assertIn("501 caracteres (máx. 500, pela documentação da API)",
                      mensagens(conferir_textos.conferir_palavras_chave("a" * 501), "ERRO"))


METADADOS = """# Metadados do episódio 01
<!-- orientação geral
## Título
isto é exemplo e não conta
-->
## Título
<!-- até 100 caracteres -->
Como o sal mudou o mundo

## DESCRICAO

Primeira linha.
<!-- comentário
de várias linhas -->
Segunda linha. <!-- nota no fim da linha -->

## Tags
sal, história
## Duração
12:34
## Notas
não é campo
## Descrição do canal
<!-- ainda vazio -->
## palavras-chave do canal
sal, história, comida
"""

ESPERADO = {
    "titulo": "Como o sal mudou o mundo",
    "descricao": "Primeira linha.\nSegunda linha.",
    "tags": "sal, história",
    "duracao": "12:34",
    "palavras_chave": "sal, história, comida",
}


class TesteMetadados(unittest.TestCase):
    def teste_secoes_e_comentarios(self) -> None:
        self.assertEqual(conferir_textos.ler_metadados(METADADOS), ESPERADO)

    def teste_crlf_e_bom(self) -> None:
        self.assertEqual(conferir_textos.ler_metadados("\ufeff" + METADADOS.replace("\n", "\r\n")), ESPERADO)

    def teste_titulos_de_secao_tolerantes(self) -> None:
        texto = ("## TÍTULO (até 100 caracteres):\nUm título\n"
                 "### Subseção não encerra\nainda é título?\n"
                 "## Descricao do Canal\nTexto do canal\n"
                 "## Palavras chave do canal\nx, y\n")
        campos = conferir_textos.ler_metadados(texto)
        self.assertEqual(campos["titulo"], "Um título\n### Subseção não encerra\nainda é título?")
        self.assertEqual(campos["descricao_canal"], "Texto do canal")
        self.assertEqual(campos["palavras_chave"], "x, y")
        self.assertEqual(conferir_textos.ler_metadados("sem seções"), {})


class TesteMainTextos(unittest.TestCase):
    def teste_arquivo_com_erro_sai_1(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            arquivo = escrever(os.path.join(d, "metadados.md"), "## Título\n" + "a" * 101 + "\n")
            codigo, saida, _ = rodar(conferir_textos.main, ["conferir_textos.py", "--arquivo", arquivo])
        self.assertEqual(codigo, 1)
        self.assertIn("101 caracteres (máx. 100)", saida)
        self.assertIn("Limites lidos em 08/12/2026: answer/57404 (título e descrição)", saida)

    def teste_opcao_vale_por_cima_do_arquivo(self) -> None:
        tags = ", ".join(f"tag {i}" for i in range(12))
        with tempfile.TemporaryDirectory() as d:
            arquivo = escrever(os.path.join(d, "metadados.md"), f"## Título\n{'a' * 101}\n## Tags\n{tags}\n")
            codigo, saida, _ = rodar(conferir_textos.main,
                                     ["conferir_textos.py", "--arquivo", arquivo, "--titulo", "Um título bom"])
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("101 caracteres", saida)
        self.assertIn("12 tags, custo", saida)

    def teste_descricao_duracao_e_json(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            descricao = escrever(os.path.join(d, "desc.txt"), "Resumo.\n00:00 Abertura\n01:00 Meio\n12:30 Fim\n")
            destino = os.path.join(d, "achados.json")
            codigo, _, _ = rodar(conferir_textos.main, ["conferir_textos.py", "--descricao", descricao,
                                                        "--duracao", "12:34", "--json", destino])
            achados = json.loads(Path(destino).read_text(encoding="utf-8"))
        self.assertEqual(codigo, 1)  # o último capítulo tem 4 s
        self.assertTrue(tem(achados, "ERRO", "o último capítulo tem menos de 10 s: 'Fim'"))

    def teste_textos_do_canal(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            canal = escrever(os.path.join(d, "canal.txt"), "Canal sobre a história da comida.\n")
            codigo, saida, _ = rodar(conferir_textos.main, ["conferir_textos.py", "--descricao-canal", canal,
                                                            "--palavras-chave", "termo um, termo dois"])
        self.assertEqual(codigo, 0)
        self.assertIn("| INFO | descrição do canal | 33 caracteres |", saida)
        self.assertIn("| INFO | palavras-chave do canal | 20 caracteres |", saida)

    def teste_duracao_ruim_no_arquivo_vira_erro(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            arquivo = escrever(os.path.join(d, "metadados.md"), "## Título\nBom título\n## Duração\n12 minutos\n")
            codigo, saida, _ = rodar(conferir_textos.main, ["conferir_textos.py", "--arquivo", arquivo])
        self.assertEqual(codigo, 1)
        self.assertIn("'12 minutos' fora do formato H:MM:SS ou M:SS", saida)

    def teste_erros_de_uso_saem_2(self) -> None:
        self.assertEqual(rodar(conferir_textos.main, ["conferir_textos.py"])[0], 2)
        self.assertEqual(rodar(conferir_textos.main, ["conferir_textos.py", "--titulo", "Oi", "--duracao", "12:61"])[0],
                         2)
        with tempfile.TemporaryDirectory() as d:
            ausente = os.path.join(d, "nao-existe.txt")
            self.assertEqual(rodar(conferir_textos.main, ["conferir_textos.py", "--descricao", ausente])[0], 2)
            vazio = escrever(os.path.join(d, "vazio.md"), "## Título\n<!-- preencher -->\n")
            codigo, _, erro = rodar(conferir_textos.main, ["conferir_textos.py", "--arquivo", vazio])
        self.assertEqual(codigo, 2)
        self.assertIn("nada para conferir", erro)


# ================================================================================================ conferir_videos

def resposta_oembed(titulo: str, autor: str, author_url: str) -> tuple[int, str, dict[str, str]]:
    return 200, json.dumps({"title": titulo, "author_name": autor, "author_url": author_url}), {}


OEMBED_CANAL_X = resposta_oembed("Vídeo bom", "Canal X", "https://www.youtube.com/@CanalX")


class TesteExtrairId(unittest.TestCase):
    def teste_formas_aceitas(self) -> None:
        formas = [
            ID,
            f" {ID} ",
            f"https://www.youtube.com/watch?v={ID}",
            f"https://www.youtube.com/watch?feature=share&v={ID}&t=42s",
            f"http://youtube.com/watch?v={ID}",
            f"https://m.youtube.com/watch?v={ID}",
            f"https://music.youtube.com/watch?v={ID}&list=RDAMVM",
            f"youtube.com/watch?v={ID}",
            f"https://youtu.be/{ID}",
            f"https://youtu.be/{ID}?si=abc&t=10",
            f"youtu.be/{ID}",
            f"https://www.youtube.com/shorts/{ID}",
            f"https://youtube.com/shorts/{ID}?feature=share",
            f"https://www.youtube.com/embed/{ID}?start=30",
            f"https://www.youtube-nocookie.com/embed/{ID}",
            f"https://www.youtube.com/live/{ID}?si=xyz",
            f"<https://www.youtube.com/watch?v={ID}>",
        ]
        for forma in formas:
            with self.subTest(forma=forma):
                self.assertEqual(conferir_videos.extrair_id(forma), ID)

    def teste_lixo_vira_none(self) -> None:
        for lixo in ("", "abc", "dQw4w9WgXc!", ID + "x", f"https://example.com/watch?v={ID}",
                     "https://www.youtube.com/watch?v=curto", "https://www.youtube.com/@canal",
                     f"https://www.youtube.com/watch?list={ID}", "https://www.youtube.com/shorts/",
                     f"https://youtu.be.example.com/{ID}", "http://[::1"):
            with self.subTest(lixo=lixo):
                self.assertIsNone(conferir_videos.extrair_id(lixo))


class TesteMesmoCanal(unittest.TestCase):
    def teste_verdadeiro(self) -> None:
        autor = "https://www.youtube.com/@CanalX"
        for canal in ("CanalX", "canalx", "@CanalX", "https://www.youtube.com/@canalx", "youtube.com/@CANALX/videos"):
            with self.subTest(canal=canal):
                self.assertIs(conferir_videos.mesmo_canal(autor, canal), True)
        self.assertIs(conferir_videos.mesmo_canal(f"https://www.youtube.com/channel/{UC_A}", UC_A), True)
        self.assertIs(conferir_videos.mesmo_canal(f"https://www.youtube.com/channel/{UC_A}",
                                                  f"https://www.youtube.com/channel/{UC_A}/videos"), True)
        self.assertIs(conferir_videos.mesmo_canal("https://www.youtube.com/@Jo%C3%A3o", "joão"), True)

    def teste_falso(self) -> None:
        self.assertIs(conferir_videos.mesmo_canal("https://www.youtube.com/@CanalX", "OutroCanal"), False)
        self.assertIs(conferir_videos.mesmo_canal(f"https://www.youtube.com/channel/{UC_A}", UC_B), False)

    def teste_indeciso(self) -> None:
        casos = [(f"https://www.youtube.com/channel/{UC_A}", "CanalX"),
                 ("https://www.youtube.com/@CanalX", UC_A),
                 ("", "CanalX"),
                 ("https://www.youtube.com/user/canalx", "canalx"),
                 ("https://www.youtube.com/@CanalX", "Nome Com Espaço"),
                 ("https://www.youtube.com/@CanalX", ""),
                 ("https://www.youtube.com/@CanalX", "https://example.com/@CanalX")]
        for autor, canal in casos:
            with self.subTest(autor=autor, canal=canal):
                self.assertIsNone(conferir_videos.mesmo_canal(autor, canal))


class TesteVideos(unittest.TestCase):
    def teste_consultar(self) -> None:
        with mock.patch.object(conferir_videos, "http_get", return_value=OEMBED_CANAL_X) as falso:
            status, dados = conferir_videos.consultar(ID)
        self.assertEqual((status, dados["title"], dados["author_name"]), (200, "Vídeo bom", "Canal X"))
        self.assertEqual(falso.call_args.args[0],
                         f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={ID}&format=json")
        with mock.patch.object(conferir_videos, "http_get", return_value=(404, "Not Found", {})):
            self.assertEqual(conferir_videos.consultar(ID), (404, {}))
        with mock.patch.object(conferir_videos, "http_get", return_value=(200, "isto não é JSON", {})):
            self.assertEqual(conferir_videos.consultar(ID), (200, {}))

    def teste_sem_resposta_tenta_de_novo(self) -> None:
        with mock.patch.object(conferir_videos, "http_get", return_value=(0, "timed out", {})) as falso, \
                mock.patch.object(conferir_videos.time, "sleep") as pausa:
            self.assertEqual(conferir_videos.consultar(ID), (0, {}))
        self.assertEqual(falso.call_count, 2)
        pausa.assert_called_once()

    def teste_leitura(self) -> None:
        self.assertEqual(conferir_videos.leitura(200), "existe (público ou não listado)")
        self.assertEqual(conferir_videos.leitura(400), "não encontrado pelo oEmbed (ID inexistente ou malformado)")
        self.assertEqual(conferir_videos.leitura(0), "sem resposta")
        self.assertEqual(conferir_videos.leitura(401), "não confirmado (HTTP 401)")

    def teste_main_200_do_canal_certo_sai_0(self) -> None:
        with mock.patch.object(conferir_videos, "http_get", return_value=OEMBED_CANAL_X):
            codigo, saida, _ = rodar(conferir_videos.main, ["conferir_videos.py", ID, "--canal", "CanalX"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("| Entrada | ID | HTTP | Leitura | Título | Canal |", saida)
        self.assertIn(f"| {ID} | {ID} | 200 | existe (público ou não listado) | Vídeo bom | Canal X |", saida)
        self.assertIn("existe: Vídeo bom; do canal certo", saida)

    def teste_main_404_sai_1(self) -> None:
        with mock.patch.object(conferir_videos, "http_get", return_value=(404, "Not Found", {})):
            codigo, saida, _ = rodar(conferir_videos.main, ["conferir_videos.py", f"https://youtu.be/{ID}"])
        self.assertEqual(codigo, 1)
        self.assertIn("| ERRO | dQw4w9WgXcQ | não encontrado pelo oEmbed (ID errado, privado ou removido) |", saida)

    def teste_main_outro_canal_sai_1(self) -> None:
        outro = resposta_oembed("Vídeo", "Outro Canal", "https://www.youtube.com/@OutroCanal")
        with mock.patch.object(conferir_videos, "http_get", return_value=outro):
            codigo, saida, _ = rodar(conferir_videos.main, ["conferir_videos.py", ID, "--canal", "CanalX"])
        self.assertEqual(codigo, 1)
        self.assertIn("é de outro canal: Outro Canal", saida)

    def teste_main_canal_indeciso_vira_info(self) -> None:
        antigo = resposta_oembed("Vídeo", "Canal X", f"https://www.youtube.com/channel/{UC_A}")
        with mock.patch.object(conferir_videos, "http_get", return_value=antigo):
            codigo, saida, _ = rodar(conferir_videos.main, ["conferir_videos.py", ID, "--canal", "CanalX"])
        self.assertEqual(codigo, 0)
        self.assertIn("| INFO | dQw4w9WgXcQ | não deu para comparar com o canal CanalX", saida)

    def teste_main_lista_json_repetido_e_lixo(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            lista = escrever(os.path.join(d, "ids.txt"),
                             f"# vídeos do episódio\n\n{ID}\nhttps://www.youtube.com/watch?v={ID}\nisto não é link\n")
            destino = os.path.join(d, "saida.json")
            with mock.patch.object(conferir_videos, "http_get", return_value=OEMBED_CANAL_X) as falso:
                codigo, saida, _ = rodar(conferir_videos.main,
                                         ["conferir_videos.py", "--lista", lista, "--json", destino])
            dados = json.loads(Path(destino).read_text(encoding="utf-8"))
        self.assertEqual(codigo, 1)  # a linha que não é link
        self.assertEqual(falso.call_count, 1)  # o mesmo ID repetido é consultado uma vez só
        self.assertEqual([v["id"] for v in dados["videos"]], [ID, ID, None])
        self.assertTrue(tem(dados["achados"], "ERRO", "não achei um ID de vídeo"))
        self.assertIn("isto não é link", saida)

    def teste_main_sem_entrada_sai_2(self) -> None:
        self.assertEqual(rodar(conferir_videos.main, ["conferir_videos.py"])[0], 2)
        with tempfile.TemporaryDirectory() as d:
            ausente = os.path.join(d, "nao-existe.txt")
            self.assertEqual(rodar(conferir_videos.main, ["conferir_videos.py", "--lista", ausente])[0], 2)


# ================================================================================================ conferir_fontes

class TesteNormalizar(unittest.TestCase):
    def teste_trocas_pedidas(self) -> None:
        n = conferir_fontes.normalizar
        self.assertEqual(n("\ufb01rst \ufb02ow e\ufb00ect o\ufb03ce wa\ufb04e"), "first flow effect office waffle")
        self.assertEqual(n("100\u00a0mil e 2\u202f000 e 3\u20070"), "100 mil e 2 000 e 3 0")
        self.assertEqual(n("\u201cAspas\u201d e \u2018simples\u2019"), "\"aspas\" e 'simples'")
        self.assertEqual(n("infor\u00admação"), "informação")
        self.assertEqual(n("cerca de \x0150%"), "cerca de 50%")  # o \x01 que um PDF pôs no lugar do til
        self.assertEqual(n("infor-\nmação e infor-  \n   mação"), "informação e informação")
        self.assertEqual(n("  Muitos \n\t espaços  "), "muitos espaços")
        self.assertEqual(n("AT&amp;T &lt;b&gt;"), "at&t <b>")
        self.assertEqual(n("10\u201320 \u2014 x \u2212 y"), "10-20 - x - y")
        self.assertEqual(n("\u2248 5 e \u223c 6"), "~ 5 e ~ 6")

    def teste_invisiveis_e_acentos(self) -> None:
        n = conferir_fontes.normalizar
        self.assertEqual(n("pala\u200bvra\ufeff"), "palavra")
        self.assertEqual(n("informac\u0327a\u0303o"), n("informação"))  # acento decomposto, comum em PDF
        self.assertEqual(n("fim da página\x0cpróxima"), "fim da página próxima")  # quebra de página vira espaço
        self.assertEqual(n("infor\u00ad\nmação"), "informação")
        self.assertEqual(n("COVID\u201119"), "covid-19")

    def teste_procurar(self) -> None:
        self.assertEqual(conferir_fontes.procurar("O Brasil tem 200 milhões", "brasil  TEM"), 2)
        self.assertEqual(conferir_fontes.procurar("Texto qualquer", ""), -1)
        self.assertEqual(conferir_fontes.procurar("Texto qualquer", "\u00ad "), -1)
        self.assertEqual(conferir_fontes.procurar("Texto", "outro"), -1)


ENCHIMENTO = "<p>" + "Parágrafo de enchimento para a página ter texto de verdade. " * 5 + "</p>"
PAGINA = ("<html><head><meta charset='utf-8'><title>Relatório</title><style>p {color: red}</style>"
          "<script>var segredo = 'Escondido no script';</script></head><body>"
          "<!-- comentário escondido -->"
          "<p>A taxa caiu para <b>12,5%</b> em 2023, segundo o <a href='#'>IBGE</a>.</p>"
          "<p>Emissões de CO<sub>2</sub> subiram&nbsp;3%.</p>" + ENCHIMENTO + "</body></html>")


class TesteFontes(unittest.TestCase):
    def teste_html_sem_script_estilo_e_comentario(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            url = Path(escrever(os.path.join(d, "fonte.html"), PAGINA)).as_uri()
            tipo, texto = conferir_fontes.baixar(url, None)
        self.assertEqual(tipo, "html")
        for escondido in ("Escondido", "color", "comentário escondido"):
            self.assertNotIn(escondido, texto)
        self.assertGreaterEqual(conferir_fontes.procurar(texto, "segundo o IBGE."), 0)  # sem espaço antes do ponto
        self.assertGreaterEqual(conferir_fontes.procurar(texto, "Emissões de CO2 subiram 3%"), 0)

    def teste_html_em_iso_8859_1(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            caminho = Path(d, "antiga.html")
            caminho.write_bytes("<meta charset=\"iso-8859-1\"><p>Ação \u201cpública\u201d</p>".encode("cp1252"))
            _tipo, texto = conferir_fontes.baixar(caminho.as_uri(), None)
        self.assertIn("Ação \u201cpública\u201d", texto)  # lido como Windows-1252, como no navegador

    def teste_main_ok_falta_erro_e_linha_invalida(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            url = Path(escrever(os.path.join(d, "fonte.html"), PAGINA)).as_uri()
            ausente = Path(d, "nao-existe.html").as_uri()
            escrever(os.path.join(d, "checagem.tsv"),
                     "id\turl\ttrecho\n"
                     "# comentário\n"
                     "\n"
                     f"a1\t{url}\tA taxa caiu para 12,5% em 2023, segundo o IBGE.\n"
                     f"b2\t{url}\tfrase que não está na fonte\n"
                     f"c3\t{ausente}\tqualquer coisa\n"
                     "linha sem tabulação\n")
            codigo, saida, _ = rodar(conferir_fontes.main, ["conferir_fontes.py", d])
            resultado = Path(d, "checagem-resultado.txt").read_bytes().decode("utf-8")
            tem_cache = os.path.exists(os.path.join(d, "_cache_fontes"))
        self.assertEqual(codigo, 1)
        self.assertTrue(resultado.startswith("Checagem de fontes, "))
        self.assertIn("OK    a1  (html)  ...", resultado)
        self.assertIn("a taxa caiu para 12,5% em 2023, segundo o ibge.", resultado)
        self.assertIn(f"FALTA b2  (html)  {url}\n      trecho: frase que não está na fonte\n", resultado)
        self.assertIn(f"ERRO  c3  {ausente}\n      ", resultado)
        self.assertIn("LINHA INVÁLIDA: linha sem tabulação", resultado)
        self.assertTrue(resultado.endswith("\n\n1 de 4 trechos encontrados.\n"))
        self.assertNotIn("\r\n", resultado)
        self.assertEqual(saida, resultado)  # o que aparece na tela é o que fica no arquivo
        self.assertFalse(tem_cache)  # arquivo local não vai para o cache

    def teste_main_sem_cache_tsv_e_saida(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            tsv = escrever(os.path.join(d, "outro.tsv"), "x1\thttps://exemplo.invalid/a\tTexto da fonte\n")
            destino = os.path.join(d, "res", "resultado.txt")
            with mock.patch.object(conferir_fontes, "_abrir", return_value=b"<p>Texto da fonte</p>"):
                codigo, saida, _ = rodar(conferir_fontes.main, ["conferir_fontes.py", d, "--tsv", tsv,
                                                                "--saida", destino, "--sem-cache"])
            gravado = os.path.isfile(destino)
            tem_cache = os.path.exists(os.path.join(d, "_cache_fontes"))
        self.assertEqual(codigo, 0, saida)
        self.assertTrue(gravado)
        self.assertFalse(tem_cache)
        self.assertIn("1 de 1 trechos encontrados.", saida)

    def teste_cache_guarda_e_reaproveita(self) -> None:
        url = "https://exemplo.invalid/relatorio"
        with tempfile.TemporaryDirectory() as d:
            cache = os.path.join(d, "_cache_fontes")
            with mock.patch.object(conferir_fontes, "_abrir", return_value=b"<p>Texto da fonte</p>") as abrir:
                primeiro = conferir_fontes.baixar(url, cache)
                segundo = conferir_fontes.baixar(url, cache)
                sem_cache = conferir_fontes.baixar(url, None)
            guardado = Path(cache, hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]).read_bytes()
        self.assertEqual(abrir.call_count, 2)  # o segundo veio do cache; o sem cache baixou de novo
        self.assertEqual(primeiro, segundo)
        self.assertEqual(primeiro, sem_cache)
        self.assertEqual(guardado, b"<p>Texto da fonte</p>")

    def teste_mesma_fonte_lida_uma_vez_por_rodada(self) -> None:
        memoria: dict[str, tuple[str, str] | Exception] = {}
        with mock.patch.object(conferir_fontes, "_abrir", return_value=b"<p>Um dois tres quatro</p>") as abrir:
            primeiro = conferir_fontes.conferir_linha("a\thttps://exemplo.invalid/x\tdois tres", None, memoria)
            segundo = conferir_fontes.conferir_linha("b\thttps://exemplo.invalid/x\tquatro", None, memoria)
        self.assertTrue(primeiro[0] and segundo[0])
        self.assertEqual(abrir.call_count, 1)

    def teste_linhas_invalidas_e_esquema(self) -> None:
        for linha in ("só uma coluna", "a\tb", "a\tb\tc\td", "a\t\tc", "a\tfile:///x\t   "):
            with self.subTest(linha=linha):
                achou, texto = conferir_fontes.conferir_linha(linha, None)
                self.assertFalse(achou)
                self.assertTrue(texto.startswith("LINHA INVÁLIDA: "), texto)
        achou, texto = conferir_fontes.conferir_linha("f1\tftp://exemplo.invalid/a\ttrecho", None)
        self.assertFalse(achou)
        self.assertTrue(texto.startswith("ERRO  f1  ftp://exemplo.invalid/a\n      ValueError: "), texto)

    def teste_falta_em_fonte_quase_vazia_avisa(self) -> None:
        with mock.patch.object(conferir_fontes, "_abrir", return_value=b"<html><body><div id='app'></div></body>"):
            achou, texto = conferir_fontes.conferir_linha("z9\thttps://exemplo.invalid/app\tqualquer frase", None)
        self.assertFalse(achou)
        self.assertIn("a fonte veio com só 0 caracteres de texto", texto)

    def teste_ler_linhas(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            caminho = Path(d, "c.tsv")
            caminho.write_bytes("\ufeffID\tURL\tTrecho\n  # recuado\n\n\t\na\tb\tc\n".encode("utf-8"))
            self.assertEqual(conferir_fontes.ler_linhas(str(caminho)), ["a\tb\tc"])

    def teste_tsv_sem_trechos_sai_1(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            escrever(os.path.join(d, "checagem.tsv"), "id\turl\ttrecho\n# nada ainda\n")
            codigo, saida, _ = rodar(conferir_fontes.main, ["conferir_fontes.py", d])
        self.assertEqual(codigo, 1)
        self.assertIn("0 de 0 trechos encontrados.", saida)

    def teste_erros_de_uso_saem_2(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(rodar(conferir_fontes.main, ["conferir_fontes.py", d])[0], 2)  # sem checagem.tsv
            self.assertEqual(rodar(conferir_fontes.main, ["conferir_fontes.py", os.path.join(d, "nao-existe")])[0], 2)

    def teste_pdf_sem_pymupdf(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            caminho = Path(d, "falso.pdf")
            caminho.write_bytes(b"%PDF-1.4\n%falso\n")
            with mock.patch.dict(sys.modules, {"pymupdf": None, "fitz": None}), \
                    self.assertRaises(RuntimeError) as contexto:
                conferir_fontes.baixar(caminho.as_uri(), None)
        self.assertEqual(str(contexto.exception),
                         "PDF: instale o PyMuPDF com o OK do dono (python -m pip install pymupdf)")

    @unittest.skipUnless(TEM_FITZ, "PyMuPDF (fitz) não está instalado")
    def teste_pdf(self) -> None:
        import fitz  # noqa: PLC0415 (só quando o PyMuPDF existe)
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "fonte.pdf")
            doc = fitz.open()
            pagina = doc.new_page()
            pagina.insert_text((72, 72), "The global average rose by 1.1 degrees since 1850.", fontsize=11)
            pagina.insert_text((72, 120), "Scientific infor-\nmation matters.", fontsize=11)
            doc.save(caminho)
            doc.close()
            url = Path(caminho).as_uri()
            tipo, texto = conferir_fontes.baixar(url, None)
            achou, resultado = conferir_fontes.conferir_linha(f"p1\t{url}\tglobal average rose by 1.1 degrees", None)
        self.assertEqual(tipo, "pdf")
        self.assertTrue(achou, resultado)
        self.assertTrue(resultado.startswith("OK    p1  (pdf)  ..."), resultado)
        self.assertGreaterEqual(conferir_fontes.procurar(texto, "scientific information matters"), 0)


if __name__ == "__main__":
    unittest.main()
