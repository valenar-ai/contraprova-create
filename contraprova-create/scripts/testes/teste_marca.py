"""Testes do gerar_marca.py e do folha_contato.py (unittest; só biblioteca padrão e Pillow).

Uso, de qualquer pasta:
  python -I scripts/testes/teste_marca.py
Sem o Pillow, os testes que desenham são pulados (os de config, contraste e CSV rodam assim mesmo).
"""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from typing import Any

PASTA_SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PASTA_SCRIPTS)
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill

import conferir_ativos  # noqa: E402
import folha_contato  # noqa: E402
import gerar_marca  # noqa: E402
from _comum import PASTA_ASSETS  # noqa: E402

try:
    from PIL import Image, ImageChops, ImageDraw
    TEM_PILLOW = True
except ImportError:  # os testes que desenham são pulados
    TEM_PILLOW = False

SEM_PILLOW = "Pillow não instalado"
EXEMPLO = os.path.join(PASTA_ASSETS, "exemplos", "marca.json")
FONTE_TITULO = os.path.join(PASTA_ASSETS, "fonts", "Montserrat-Black.otf")
FONTE_TEXTO = os.path.join(PASTA_ASSETS, "fonts", "Montserrat-Bold.otf")
FUNDO = (20, 23, 28)  # #14171C


def config_teste(**mudancas: Any) -> dict[str, Any]:
    cfg: dict[str, Any] = {
        "nome": "Canal de Teste",
        "slogan": "Ciência com calma, toda semana.",
        "monograma": "CT",
        "simbolo": None,
        "cores": {"fundo": "#14171C", "superficie": "#232830", "texto": "#F2F4F7", "secundaria": "#8E9AAB",
                  "destaque": "#FFB000"},
        "fontes": {"titulo": "fonts/Montserrat-Black.otf", "texto": "fonts/Montserrat-Bold.otf"},
        "banner": {"linha_extra": "TEMA UM · TEMA DOIS · TEMA TRÊS"},
        "thumbs": [
            {"arquivo": "thumb-modelo-1.jpg", "texto": "AÇÃO É ÍNDICE DE TUDO", "destaque": "ÍNDICE", "selo": "EP 01"},
            {"arquivo": "thumb-modelo-2.jpg", "texto": "ÇÃO ÕES", "destaque": "NUNCA VISTO", "selo": "EP 02"},
        ],
        "selo_canto": "superior-esquerdo",
    }
    cfg.update(mudancas)
    return cfg


def gravar_config(pasta: str, cfg: dict[str, Any], nome: str = "marca.json") -> str:
    caminho = os.path.join(pasta, nome)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False)
    return caminho


def rodar(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-I", "-B", os.path.join(PASTA_SCRIPTS, script), *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)


def silencioso(funcao: Any, *args: Any) -> tuple[Any, str, str]:
    saida, erro = io.StringIO(), io.StringIO()
    with redirect_stdout(saida), redirect_stderr(erro):
        resultado = funcao(*args)
    return resultado, saida.getvalue(), erro.getvalue()


def mesmo_caminho(a: str, b: str) -> bool:
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def dentro(caixa: tuple[int, int, int, int], area: tuple[int, int, int, int]) -> bool:
    return caixa[0] >= area[0] and caixa[1] >= area[1] and caixa[2] <= area[2] and caixa[3] <= area[3]


class PastaTemporaria(unittest.TestCase):
    def setUp(self) -> None:
        self.pasta = tempfile.mkdtemp(prefix="teste_marca_")
        self.addCleanup(shutil.rmtree, self.pasta, ignore_errors=True)


# --------------------------------------------------------------------------------------------------- cores (sem Pillow)

class TesteCores(unittest.TestCase):
    def test_contraste_preto_e_branco(self) -> None:
        self.assertEqual(gerar_marca.contraste((0, 0, 0), (255, 255, 255)), 21.0)

    def test_contraste_valor_do_meio(self) -> None:
        # #767676 sobre branco é o cinza mais claro que passa 4,5:1 (valor conhecido: 4,54:1)
        self.assertAlmostEqual(gerar_marca.contraste((118, 118, 118), (255, 255, 255)), 4.54, places=2)
        self.assertEqual(gerar_marca.contraste((255, 176, 0), (20, 23, 28)),
                         gerar_marca.contraste((20, 23, 28), (255, 176, 0)))
        self.assertEqual(gerar_marca.contraste((90, 90, 90), (90, 90, 90)), 1.0)

    def test_cor(self) -> None:
        self.assertEqual(gerar_marca.cor("#14171C"), (20, 23, 28))
        self.assertEqual(gerar_marca.cor("fff"), (255, 255, 255))
        self.assertEqual(gerar_marca.cor(" #abc "), (170, 187, 204))
        for ruim in ("#12345", "azul", "#GGGGGG", 123, None):
            with self.assertRaises(ValueError):
                gerar_marca.cor(ruim)  # type: ignore[arg-type]


# -------------------------------------------------------------------------------------------------- config (sem Pillow)

class TesteConfig(PastaTemporaria):
    def ler(self, cfg: dict[str, Any]) -> dict[str, Any]:
        return gerar_marca.ler_config(gravar_config(self.pasta, cfg))

    def test_canto_inferior_direito_recusado(self) -> None:
        with self.assertRaises(gerar_marca.ErroConfig) as ctx:
            self.ler(config_teste(selo_canto="inferior-direito"))
        self.assertIn("carimbo de duração", str(ctx.exception))
        with self.assertRaises(gerar_marca.ErroConfig):
            self.ler(config_teste(selo_canto="inferior_direito"))
        with self.assertRaises(gerar_marca.ErroConfig):
            self.ler(config_teste(selo_canto="meio"))

    def test_fonte_cai_na_pasta_da_skill(self) -> None:
        cfg = self.ler(config_teste())  # a pasta temporária não tem fonts/
        self.assertTrue(mesmo_caminho(cfg["fontes"]["titulo"], FONTE_TITULO))
        self.assertTrue(mesmo_caminho(cfg["fontes"]["texto"], FONTE_TEXTO))

    def test_fonte_da_pasta_do_config_tem_prioridade(self) -> None:
        os.makedirs(os.path.join(self.pasta, "fonts"))
        local = os.path.join(self.pasta, "fonts", "Montserrat-Bold.otf")
        shutil.copyfile(FONTE_TEXTO, local)
        cfg = self.ler(config_teste())
        self.assertTrue(mesmo_caminho(cfg["fontes"]["texto"], local))

    def test_fonte_inexistente_para(self) -> None:
        with self.assertRaises(gerar_marca.ErroConfig) as ctx:
            self.ler(config_teste(fontes={"titulo": "fonts/NaoExiste-Black.otf", "texto": "fonts/Montserrat-Bold.otf"}))
        self.assertIn("NaoExiste-Black.otf", str(ctx.exception))

    def test_padroes(self) -> None:
        cfg = self.ler({"nome": "Canal Exemplo"})
        self.assertEqual(cfg["monograma"], "CE")
        self.assertEqual(cfg["selo_canto"], "superior-esquerdo")
        self.assertEqual(cfg["cores"], gerar_marca.CORES_PADRAO)
        self.assertEqual([t["arquivo"] for t in cfg["thumbs"]], ["thumb-modelo-1.jpg"])
        self.assertIsNone(cfg["simbolo"])

    def test_campos_invalidos(self) -> None:
        ruins = [
            {"nome": ""},
            config_teste(monograma="ABCD"),
            config_teste(cores={"fundo": "preto"}),
            config_teste(thumbs=[{"arquivo": "../fora.jpg", "texto": "OI"}]),
            config_teste(thumbs=[{"arquivo": "capa.png", "texto": "OI"}]),
            config_teste(thumbs=[{"arquivo": "a.jpg", "texto": "OI"}, {"arquivo": "A.jpg", "texto": "OLÁ"}]),
            config_teste(thumbs=[{"arquivo": "a.jpg", "texto": ""}]),
            config_teste(nome="N" * 81),
            config_teste(simbolo="nao-existe.png"),
        ]
        for cfg in ruins:
            with self.subTest(cfg=str(cfg)[:60]), self.assertRaises(gerar_marca.ErroConfig):
                self.ler(cfg)

    def test_arquivo_ilegivel(self) -> None:
        with self.assertRaises(gerar_marca.ErroConfig):
            gerar_marca.ler_config(os.path.join(self.pasta, "nao-existe.json"))
        quebrado = os.path.join(self.pasta, "quebrado.json")
        with open(quebrado, "w", encoding="utf-8") as f:
            f.write("{ nome: ")
        with self.assertRaises(gerar_marca.ErroConfig):
            gerar_marca.ler_config(quebrado)

    def test_exemplo_carrega(self) -> None:
        cfg = gerar_marca.ler_config(EXEMPLO)
        self.assertEqual(cfg["nome"], "Canal Exemplo")
        self.assertTrue(mesmo_caminho(cfg["fontes"]["titulo"], FONTE_TITULO))
        self.assertNotEqual(cfg["selo_canto"], "inferior-direito")


# ----------------------------------------------------------------------------------------------------- linha de comando

class TesteLinhaDeComando(PastaTemporaria):
    def test_canto_inferior_direito_sai_com_1(self) -> None:
        r = rodar("gerar_marca.py", "--config", gravar_config(self.pasta, config_teste(selo_canto="inferior-direito")),
                  "--saida", os.path.join(self.pasta, "saida"))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("carimbo de duração", r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.pasta, "saida")))

    def test_ativo_desconhecido_sai_com_2(self) -> None:
        r = rodar("gerar_marca.py", "--config", EXEMPLO, "--saida", self.pasta, "logo")
        self.assertEqual(r.returncode, 2)

    def test_ajuda(self) -> None:
        for script in ("gerar_marca.py", "folha_contato.py"):
            r = rodar(script, "--help")
            self.assertEqual(r.returncode, 0, script)
            self.assertIn("Uso:", r.stdout)

    def test_folha_extensao_errada_sai_com_2(self) -> None:
        r = rodar("folha_contato.py", "--modo", "legibilidade", "--imagens", self.pasta, "--saida", "folha.gif")
        self.assertEqual(r.returncode, 2)

    @unittest.skipUnless(TEM_PILLOW, SEM_PILLOW)
    def test_folha_sem_imagens_sai_com_1(self) -> None:
        r = rodar("folha_contato.py", "--modo", "legibilidade", "--imagens", self.pasta, "--saida",
                  os.path.join(self.pasta, "folha.png"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("nenhuma imagem", r.stderr)


# ------------------------------------------------------------------------------------------------------------- o kit

@unittest.skipUnless(TEM_PILLOW, SEM_PILLOW)
class TesteKit(unittest.TestCase):
    """Gera o kit inteiro uma vez, de um config numa pasta temporária, e confere cada arquivo."""

    pasta: str
    saida: str
    cfg: dict[str, Any]
    escritos: list[str]

    @classmethod
    def setUpClass(cls) -> None:
        cls.pasta = tempfile.mkdtemp(prefix="teste_kit_")
        cls.saida = os.path.join(cls.pasta, "assets")
        cls.cfg = gerar_marca.ler_config(gravar_config(cls.pasta, config_teste()))
        cls.escritos = gerar_marca.gerar(cls.cfg, cls.saida, [])

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.pasta, ignore_errors=True)

    def arquivo(self, nome: str) -> str:
        return os.path.join(self.saida, nome)

    def test_arquivos(self) -> None:
        esperados = {"avatar-800.png", "banner-2560x1440.png", "banner-2560x1440-guia.png", "marca-dagua-150.png",
                     "thumb-modelo-1.jpg", "thumb-modelo-2.jpg", "brand-board.png"}
        self.assertEqual({os.path.basename(c) for c in self.escritos}, esperados)
        self.assertEqual(set(os.listdir(self.saida)), esperados)  # nenhum .tmp sobrando

    def test_tamanhos_formatos_e_modos(self) -> None:
        casos = [("avatar-800.png", (800, 800), "PNG", "RGB"), ("banner-2560x1440.png", (2560, 1440), "PNG", "RGB"),
                 ("banner-2560x1440-guia.png", (2560, 1440), "PNG", "RGB"),
                 ("marca-dagua-150.png", (150, 150), "PNG", "RGBA"),
                 ("thumb-modelo-1.jpg", (3840, 2160), "JPEG", "RGB"),
                 ("thumb-modelo-2.jpg", (3840, 2160), "JPEG", "RGB"),
                 ("brand-board.png", (1920, 1080), "PNG", "RGB")]
        for nome, tamanho, formato, modo in casos:
            with self.subTest(nome), Image.open(self.arquivo(nome)) as im:
                self.assertEqual(im.size, tamanho)
                self.assertEqual(im.format, formato)
                self.assertEqual(im.mode, modo)

    def test_marca_dagua_transparente_e_clara(self) -> None:
        with Image.open(self.arquivo("marca-dagua-150.png")) as im:
            alfa = im.getchannel("A")
            for canto in ((0, 0), (149, 0), (0, 149), (149, 149)):
                self.assertEqual(alfa.getpixel(canto), 0, canto)
            self.assertEqual(alfa.getextrema()[1], 255)
            opaca = Image.new("L", im.size, 0)
            opaca.paste(im.convert("L"), (0, 0), alfa.point(lambda v: 255 if v == 255 else 0))
            self.assertGreater(opaca.getextrema()[1], 220)  # a marca é clara
            contorno = alfa.point(lambda v: 255 if 40 < v < 230 else 0)
            self.assertIsNotNone(contorno.getbbox())  # há contorno/sombra semitransparente

    def test_avatar_opaco_e_no_circulo(self) -> None:
        with Image.open(self.arquivo("avatar-800.png")) as im:
            fundo = Image.new("RGB", im.size, FUNDO)
            tinta = ImageChops.difference(im.convert("RGB"), fundo).convert("L").point(lambda v: 255 if v > 8 else 0)
            fora = Image.new("L", im.size, 255)
            ImageDraw.Draw(fora).ellipse((40, 40, 759, 759), fill=0)  # círculo inscrito com 5% de folga
            self.assertIsNone(ImageChops.multiply(tinta, fora).getbbox())

    def test_conferir_sem_erro(self) -> None:
        pares = [("avatar-800.png", "avatar"), ("banner-2560x1440.png", "banner"),
                 ("marca-dagua-150.png", "marca_dagua"), ("thumb-modelo-1.jpg", "thumb"),
                 ("thumb-modelo-2.jpg", "thumb")]
        for nome, tipo in pares:
            achados = conferir_ativos.conferir(self.arquivo(nome), tipo)
            with self.subTest(nome):
                self.assertFalse([a for a in achados if a["nivel"] in ("ERRO", "AVISO")], achados)

    def test_canto_da_duracao_so_tem_fundo(self) -> None:
        for nome in ("thumb-modelo-1.jpg", "thumb-modelo-2.jpg"):
            with Image.open(self.arquivo(nome)) as im:
                w, h = im.size
                canto = im.convert("RGB").crop((int(w * 0.82), int(h * 0.88), w, h))
                for (menor, maior), alvo in zip(canto.getextrema(), FUNDO):
                    with self.subTest(nome):
                        self.assertLessEqual(max(abs(menor - alvo), abs(maior - alvo)), 12)

    def test_margens_da_thumb(self) -> None:
        for nome in ("thumb-modelo-1.jpg", "thumb-modelo-2.jpg"):
            with Image.open(self.arquivo(nome)) as im:
                w, h = im.size
                dif = ImageChops.difference(im.convert("RGB"), Image.new("RGB", im.size, FUNDO))
                caixa = dif.convert("L").point(lambda v: 255 if v > 24 else 0).getbbox()
                self.assertIsNotNone(caixa)
                self.assertTrue(dentro(caixa, (int(w * 0.05), int(h * 0.05), w - int(w * 0.05), h - int(h * 0.05))),
                                (nome, caixa))

    def test_banner_so_tem_conteudo_na_area_segura(self) -> None:
        area = conferir_ativos.area_segura(2560, 1440)
        for nome, caixa in gerar_marca.caixas_banner(self.cfg).items():
            self.assertTrue(dentro(caixa, area), (nome, caixa, area))
        com_texto = gerar_marca.desenhar_banner(self.cfg, False)
        so_fundo = gerar_marca.desenhar_fundo_banner(self.cfg)
        conteudo = ImageChops.difference(com_texto, so_fundo).getbbox()
        self.assertIsNotNone(conteudo)
        self.assertTrue(dentro(conteudo, area), (conteudo, area))
        with Image.open(self.arquivo("banner-2560x1440.png")) as gravado:
            self.assertIsNone(ImageChops.difference(gravado.convert("RGB"), com_texto).getbbox())

    def test_banner_com_textos_longos_continua_na_area_segura(self) -> None:
        cfg = dict(self.cfg, nome="Laboratório Noturno de Histórias Extraordinárias e Outras Coisas",
                   slogan="Experimentos de física e química que você faz na cozinha de casa, sem gastar quase nada.",
                   banner={"linha_extra": "FÍSICA · QUÍMICA · BIOLOGIA · ASTRONOMIA · MATEMÁTICA DO DIA A DIA"})
        area = conferir_ativos.area_segura(2560, 1440)
        conteudo = ImageChops.difference(gerar_marca.desenhar_banner(cfg, False),
                                         gerar_marca.desenhar_fundo_banner(cfg)).getbbox()
        self.assertTrue(dentro(conteudo, area), (conteudo, area))
        self.assertEqual([linha["campo"] for linha in gerar_marca._layout_banner(cfg)["linhas"]][:2], ["nome", "nome"])

    def test_guia_desenha_a_area_segura(self) -> None:
        x0, y0, _, _ = conferir_ativos.area_segura(2560, 1440)
        with Image.open(self.arquivo("banner-2560x1440-guia.png")) as guia:
            self.assertEqual(guia.convert("RGB").getpixel((x0 + 5, y0 - 2)), gerar_marca.COR_GUIA)

    def test_texto_da_thumb(self) -> None:
        um, dois = (gerar_marca._layout_thumb(self.cfg, item) for item in self.cfg["thumbs"])
        for lay in (um, dois):
            self.assertLessEqual(len(lay["texto"]["linhas"]), 3)
            self.assertLessEqual(lay["texto"]["caixa"][2], round(0.55 * 3840))
        self.assertFalse(um["texto"]["extra"])
        destacadas = [linha["texto"][slice(*linha["destaque"])] for linha in um["texto"]["linhas"] if linha["destaque"]]
        self.assertEqual(destacadas, ["ÍNDICE"])
        self.assertTrue(dois["texto"]["extra"])  # "NUNCA VISTO" não está no texto: vira a última linha
        self.assertEqual(dois["texto"]["linhas"][-1]["texto"], "NUNCA VISTO")

    def test_selo_em_cada_canto_permitido(self) -> None:
        for canto in gerar_marca.CANTOS:
            lay = gerar_marca._layout_thumb(dict(self.cfg, selo_canto=canto), self.cfg["thumbs"][0])
            sx0, sy0, sx1, sy1 = lay["selo"]["caixa"]
            px0, py0, _, _ = lay["proibido"]
            with self.subTest(canto):
                self.assertTrue(sx1 <= px0 or sy1 <= py0)  # nunca no canto da duração
                if canto == "superior-esquerdo":
                    self.assertEqual((sx0, sy0), (lay["margem"], lay["margem"]))
                elif canto == "superior-direito":
                    self.assertGreater(sx0, 3840 / 2)
                    self.assertLess(sy1, 2160 / 3)
                else:
                    self.assertEqual(sx0, lay["margem"])
                    self.assertGreater(sy0, 2160 / 2)

    def test_acentos_tem_glifo_proprio(self) -> None:
        fonte = gerar_marca._fonte(self.cfg["fontes"]["titulo"], 120)

        def desenho(texto: str) -> bytes:
            tela = Image.new("L", (240, 240), 0)
            ImageDraw.Draw(tela).text((40, 180), texto, font=fonte, fill=255, anchor="ls")
            return tela.tobytes()

        sem_glifo = desenho("")  # área de uso privado: a Montserrat não tem
        for letra in "ÇÃÕÉÍçãõéí":
            with self.subTest(letra):
                self.assertNotEqual(desenho(letra), sem_glifo)
        self.assertLess(gerar_marca._caixa_tinta(fonte, "É")[1], gerar_marca._caixa_tinta(fonte, "E")[1])

    def test_ajustar_fonte(self) -> None:
        fonte = gerar_marca.ajustar_fonte("CANAL EXEMPLO", FONTE_TITULO, 500, 200)
        self.assertLessEqual(fonte.size, 200)
        self.assertLessEqual(gerar_marca._largura(fonte, "CANAL EXEMPLO"), 500)
        maior = gerar_marca._fonte(FONTE_TITULO, fonte.size + 1)
        self.assertGreater(gerar_marca._largura(maior, "CANAL EXEMPLO"), 500)  # é a maior que cabe
        self.assertEqual(gerar_marca.ajustar_fonte("CANAL EXEMPLO", FONTE_TITULO, 5, 200).size, 12)
        self.assertEqual(gerar_marca.ajustar_fonte("OI", FONTE_TITULO, 5000, 90).size, 90)

    def test_gerar_so_o_pedido(self) -> None:
        pasta = tempfile.mkdtemp(prefix="teste_parcial_")
        self.addCleanup(shutil.rmtree, pasta, ignore_errors=True)
        escritos = gerar_marca.gerar(self.cfg, pasta, ["banner", "avatar"])
        self.assertEqual([os.path.basename(c) for c in escritos], ["avatar-800.png", "banner-2560x1440.png"])
        with self.assertRaises(ValueError):
            gerar_marca.gerar(self.cfg, pasta, ["logo"])


@unittest.skipUnless(TEM_PILLOW, SEM_PILLOW)
class TesteSimbolo(PastaTemporaria):
    def test_simbolo_png_no_lugar_do_monograma(self) -> None:
        simbolo = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
        ImageDraw.Draw(simbolo).ellipse((150, 150, 450, 450), fill=(215, 38, 61, 255))
        simbolo.save(os.path.join(self.pasta, "simbolo.png"))
        cfg = gerar_marca.ler_config(gravar_config(self.pasta, config_teste(simbolo="simbolo.png")))
        avatar = gerar_marca.desenhar_avatar(cfg)
        self.assertEqual(avatar.getpixel((400, 400)), (215, 38, 61))
        marca = gerar_marca.desenhar_marca_dagua(cfg)
        r, g, b, a = marca.getpixel((75, 75))
        self.assertEqual(a, 255)
        self.assertGreater(min(r, g, b), 200)  # na marca d'água o símbolo vira silhueta clara


# ---------------------------------------------------------------------------------------------------------- exemplo

@unittest.skipUnless(TEM_PILLOW, SEM_PILLOW)
class TesteExemplo(PastaTemporaria):
    def test_exemplo_gera_sem_erro(self) -> None:
        codigo, saida, _ = silencioso(gerar_marca.main, ["--config", EXEMPLO, "--saida", self.pasta])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("0 erro(s)", saida)
        nomes = set(os.listdir(self.pasta))
        self.assertTrue({"avatar-800.png", "banner-2560x1440.png", "brand-board.png"} <= nomes)
        thumbs = [n for n in nomes if n.startswith("thumb-")]
        self.assertEqual(len(thumbs), len(gerar_marca.ler_config(EXEMPLO)["thumbs"]))


# ---------------------------------------------------------------------------------------------------- folha_contato

class TesteCsv(PastaTemporaria):
    def test_rotulos_do_csv(self) -> None:
        caminho = os.path.join(self.pasta, "videos.csv")
        with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
            f.write("id,titulo,url,views,likes\r\n"
                    "abc123def45,Título com acento,https://x,12345,10\r\n"
                    "xyz,\"Vírgula, no título\",,,\r\n"
                    "flt,Float,,987.0,\r\n"
                    ",linha sem id,,5,\r\n")
        dados = folha_contato.rotulos_do_csv(caminho)
        self.assertEqual(dados, {"abc123def45": (12345, "Título com acento"), "xyz": (-1, "Vírgula, no título"),
                                 "flt": (987, "Float")})

    def test_csv_sem_coluna(self) -> None:
        caminho = os.path.join(self.pasta, "ruim.csv")
        with open(caminho, "w", encoding="utf-8") as f:
            f.write("id,titulo\nabc,Oi\n")
        with self.assertRaises(ValueError):
            folha_contato.rotulos_do_csv(caminho)

    def test_itens_concorrentes(self) -> None:
        nomes = ("aaa.jpg", "bbb.webp", "ccc.png", "Um título [dQw4w9WgXcQ].jpg")
        imagens = [os.path.join(self.pasta, n) for n in nomes]
        dados = {"aaa": (10, "A"), "bbb": (1000, "B"), "dQw4w9WgXcQ": (500, "")}
        escolhidas, rotulos = folha_contato.itens_concorrentes(imagens, dados, 10)
        self.assertEqual([os.path.basename(c) for c in escolhidas],
                         ["bbb.webp", "Um título [dQw4w9WgXcQ].jpg", "aaa.jpg", "ccc.png"])
        self.assertEqual(rotulos, ["#1 · 1.000 views · bbb\nB", "#2 · 500 views · dQw4w9WgXcQ",
                                   "#3 · 10 views · aaa\nA", "#4 · — views · ccc"])
        self.assertEqual(len(folha_contato.itens_concorrentes(imagens, dados, 2)[0]), 2)
        _, sem_csv = folha_contato.itens_concorrentes(imagens[:2], {}, 10)
        self.assertEqual(sem_csv, ["#1 · aaa", "#2 · bbb"])


class TesteListarImagens(PastaTemporaria):
    def test_filtra_extensao_nome_e_subpasta(self) -> None:
        for nome in ("b.PNG", "a.jpg", "c.webp", "e.gif", "f.bmp", "g.jpeg", "banner-2560x1440-guia.png",
                     "brand-board.png", "notas.txt", "sem-extensao"):
            with open(os.path.join(self.pasta, nome), "wb") as f:
                f.write(b"x")
        os.makedirs(os.path.join(self.pasta, "sub"))
        with open(os.path.join(self.pasta, "sub", "d.jpg"), "wb") as f:
            f.write(b"x")
        nomes = [os.path.basename(c) for c in folha_contato.listar_imagens([self.pasta])]
        self.assertEqual(nomes, ["a.jpg", "b.PNG", "c.webp", "e.gif", "f.bmp", "g.jpeg"])
        padrao = [os.path.basename(c) for c in folha_contato.listar_imagens([os.path.join(self.pasta, "*.jp*g")])]
        self.assertEqual(padrao, ["a.jpg", "g.jpeg"])
        a = os.path.join(self.pasta, "a.jpg")
        guia = os.path.join(self.pasta, "banner-2560x1440-guia.png")
        juntas = folha_contato.listar_imagens([a, a, guia, os.path.join(self.pasta, "sub")])
        self.assertEqual([os.path.basename(c) for c in juntas], ["a.jpg", "d.jpg"])
        self.assertEqual(folha_contato.listar_imagens([os.path.join(self.pasta, "nada-*.png")]), [])


@unittest.skipUnless(TEM_PILLOW, SEM_PILLOW)
class TesteFolha(PastaTemporaria):
    def imagens(self, n: int, tamanho: tuple[int, int] = (320, 180)) -> list[str]:
        caminhos = []
        for i in range(n):
            caminho = os.path.join(self.pasta, f"thumb-{i:02d}.png")
            Image.new("RGB", tamanho, (40 + 20 * i, 90, 160)).save(caminho)
            caminhos.append(caminho)
        return caminhos

    def test_tamanho_da_folha_de_legibilidade(self) -> None:
        imagens = self.imagens(7)
        rotulos = [os.path.basename(c) for c in imagens]
        folha = folha_contato.folha(imagens, rotulos, (246, 138), 3)
        m, e = folha_contato.MARGEM, folha_contato.ESPACO
        faixa = folha_contato.altura_faixa(246, 1)
        self.assertEqual(folha.size, (2 * m + 3 * 246 + 2 * e, 2 * m + 3 * (138 + faixa) + 2 * e))
        self.assertEqual(folha.size, folha_contato.dimensoes_folha(7, (246, 138), 3, 1, False))
        larga = folha_contato.folha(imagens, rotulos, (246, 138), 10)  # mais colunas que imagens: encolhe
        self.assertEqual(larga.size[0], 2 * m + 7 * 246 + 6 * e)
        com_titulo = folha_contato.folha(imagens, rotulos, (246, 138), 3, titulo="Legibilidade")
        self.assertEqual(com_titulo.size[1], folha.size[1] + folha_contato.altura_titulo())

    def test_imagem_que_nao_abre_vira_celula_vazia(self) -> None:
        imagens = self.imagens(2)
        quebrada = os.path.join(self.pasta, "quebrada.jpg")
        with open(quebrada, "wb") as f:
            f.write(b"isto nao e um jpeg")
        falhas: list[str] = []
        folha = folha_contato.folha([*imagens, quebrada], ["a", "b", "c"], (480, 270), 3, falhas=falhas)
        self.assertEqual(falhas, [quebrada])
        self.assertEqual(folha.size, folha_contato.dimensoes_folha(3, (480, 270), 3, 1, False))

    def test_previa_avatar(self) -> None:
        caminho = os.path.join(self.pasta, "avatar.png")
        Image.new("RGB", (1000, 800), (200, 30, 30)).save(caminho)  # não quadrada: corta no centro
        previa = folha_contato.previa_avatar(caminho)
        self.assertEqual(previa.mode, "RGB")
        self.assertEqual(previa.size, (800, 280))
        self.assertEqual(previa.getpixel((5, 120)), folha_contato.TEMA_CLARO)
        self.assertEqual(previa.getpixel((405, 120)), folha_contato.TEMA_ESCURO)
        centro_98 = ((400 - (98 + 72 + 48)) // 2 + 49, 72 + 49)  # painel de 400 px: 98 px, vão de 72, 48 px
        self.assertEqual(previa.getpixel(centro_98), (200, 30, 30))

    def test_main_nos_tres_modos(self) -> None:
        imagens = self.imagens(3)
        csv_caminho = os.path.join(self.pasta, "videos.csv")
        with open(csv_caminho, "w", encoding="utf-8-sig", newline="") as f:
            f.write("id,views,titulo\nthumb-01,50,Um\nthumb-02,900,Dois\n")
        casos = [
            (["--modo", "legibilidade", "--imagens", self.pasta], "legibilidade.png", "PNG"),
            (["--modo", "concorrentes", "--imagens", os.path.join(self.pasta, "*.png"), "--csv", csv_caminho,
              "--colunas", "2", "--max", "2"], "concorrentes.jpg", "JPEG"),
            (["--modo", "avatar", "--imagens", imagens[0]], "previa.png", "PNG"),
        ]
        for args, nome, formato in casos:
            saida = os.path.join(self.pasta, "saidas", nome)
            codigo, texto, erro = silencioso(folha_contato.main, [*args, "--saida", saida])
            with self.subTest(nome):
                self.assertEqual(codigo, 0, erro)
                with Image.open(saida) as im:
                    self.assertEqual(im.format, formato)
        with self.assertRaises(SystemExit) as ctx:
            silencioso(folha_contato.main, ["--modo", "avatar", "--imagens", self.pasta, "--saida", "x.tiff"])
        self.assertEqual(ctx.exception.code, 2)
        vazia = os.path.join(self.pasta, "vazia")
        os.makedirs(vazia)
        codigo, _, erro = silencioso(folha_contato.main, ["--modo", "legibilidade", "--imagens", vazia, "--saida",
                                                          os.path.join(vazia, "f.png")])
        self.assertEqual(codigo, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
