"""Testes do conferir_ativos: leitura do cabeçalho de imagem e regras oficiais. Sem rede; sem Pillow, exceto o
teste de JPEG (pulado se o Pillow faltar).

  python -I scripts/testes/teste_ativos.py
"""
from __future__ import annotations

import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPTS)
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill

import conferir_ativos as ca  # noqa: E402
from _comum import preparar_saida  # noqa: E402

try:
    import PIL  # noqa: F401
    TEM_PILLOW = True
except ImportError:
    TEM_PILLOW = False


def png(largura: int, altura: int, alfa: bool = False, enchimento: int = 0) -> bytes:
    """PNG com cabeçalho válido (o conferir só lê o cabeçalho). enchimento aumenta o peso do arquivo."""
    def pedaco(tipo: bytes, dados: bytes) -> bytes:
        return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", zlib.crc32(tipo + dados) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", largura, altura, 8, 6 if alfa else 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + pedaco(b"IHDR", ihdr) + pedaco(b"IDAT", zlib.compress(b"\x00" * 16) + b"\x00" * enchimento)
            + pedaco(b"IEND", b""))


def bmp(largura: int, altura: int) -> bytes:
    return b"BM" + struct.pack("<IHHI", 54, 0, 0, 54) + struct.pack("<IiiHHIIiiII", 40, largura, -altura, 1, 24, 0,
                                                                     0, 2835, 2835, 0, 0)


def gif(largura: int, altura: int, quadros: int) -> bytes:
    corpo = b""
    for _ in range(quadros):
        corpo += b"\x21\xf9\x04\x00\x0a\x00\x00\x00"  # extensão de controle (sem transparência)
        corpo += b"\x2c" + struct.pack("<HHHH", 0, 0, largura, altura) + b"\x00" + b"\x02" + b"\x02\x4c\x01" + b"\x00"
    return b"GIF89a" + struct.pack("<HH", largura, altura) + b"\x00\x00\x00" + corpo + b"\x3b"


class Leitura(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def gravar(self, nome: str, dados: bytes) -> str:
        caminho = os.path.join(self.tmp.name, nome)
        with open(caminho, "wb") as f:
            f.write(dados)
        return caminho

    def test_png_bmp_gif(self) -> None:
        i = ca.ler_imagem(self.gravar("a.png", png(800, 800, alfa=True)))
        self.assertEqual((i["formato"], i["largura"], i["altura"], i["transparencia"], i["animado"]),
                         ("PNG", 800, 800, True, False))
        i = ca.ler_imagem(self.gravar("b.bmp", bmp(2560, 1440)))
        self.assertEqual((i["formato"], i["largura"], i["altura"]), ("BMP", 2560, 1440))
        self.assertTrue(ca.ler_imagem(self.gravar("c.gif", gif(100, 80, 2)))["animado"])
        self.assertFalse(ca.ler_imagem(self.gravar("d.gif", gif(100, 80, 1)))["animado"])

    def test_formato_pelo_cabecalho_nao_pela_extensao(self) -> None:
        i = ca.ler_imagem(self.gravar("disfarcado.jpg", png(1280, 720)))
        self.assertEqual(i["formato"], "PNG")

    def test_arquivo_invalido_e_ausente(self) -> None:
        self.assertIsNotNone(ca.ler_imagem(self.gravar("x.png", b"nao e imagem"))["erro"])
        self.assertIsNotNone(ca.ler_imagem(os.path.join(self.tmp.name, "nao-existe.png"))["erro"])
        self.assertEqual(ca.conferir(os.path.join(self.tmp.name, "nao-existe.png"), "avatar")[0]["nivel"], "ERRO")

    @unittest.skipUnless(TEM_PILLOW, "Pillow ausente")
    def test_jpeg_e_webp(self) -> None:
        from PIL import Image
        caminho = os.path.join(self.tmp.name, "t.jpg")
        Image.new("RGB", (3840, 2160)).save(caminho, quality=90, progressive=True)
        i = ca.ler_imagem(caminho)
        self.assertEqual((i["formato"], i["largura"], i["altura"]), ("JPEG", 3840, 2160))
        caminho = os.path.join(self.tmp.name, "w.webp")
        Image.new("RGBA", (322, 124)).save(caminho, lossless=True)
        self.assertEqual(ca.ler_imagem(caminho)["largura"], 322)


class Regras(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def niveis(self, nome: str, dados: bytes, tipo: str) -> list[str]:
        caminho = os.path.join(self.tmp.name, nome)
        with open(caminho, "wb") as f:
            f.write(dados)
        return [a["nivel"] for a in ca.conferir(caminho, tipo)]

    def test_area_segura(self) -> None:
        self.assertEqual(ca.area_segura(2560, 1440), (509, 509, 2051, 931))
        x0, y0, x1, y1 = ca.area_segura(2048, 1152)
        self.assertLessEqual(x1 - x0, 1235)
        self.assertEqual(y1 - y0, 338)

    def test_avatar(self) -> None:
        self.assertIn("OK", self.niveis("a.png", png(800, 800), "avatar"))
        self.assertIn("AVISO", self.niveis("b.png", png(800, 600), "avatar"))  # não é quadrada
        self.assertIn("ERRO", self.niveis("c.gif", gif(800, 800, 3), "avatar"))  # GIF animado

    def test_banner(self) -> None:
        self.assertNotIn("ERRO", self.niveis("a.png", png(2560, 1440), "banner"))
        self.assertIn("ERRO", self.niveis("b.png", png(2047, 1152), "banner"))
        self.assertIn("AVISO", self.niveis("c.png", png(2560, 1600), "banner"))  # não é 16:9

    def test_marca_dagua(self) -> None:
        self.assertNotIn("ERRO", self.niveis("a.png", png(150, 150, alfa=True), "marca_dagua"))
        self.assertIn("ERRO", self.niveis("b.png", png(149, 149, alfa=True), "marca_dagua"))
        self.assertIn("ERRO", self.niveis("c.png", png(150, 160, alfa=True), "marca_dagua"))  # não é quadrada
        self.assertIn("ERRO", self.niveis("d.png", png(150, 150, enchimento=1_100_000), "marca_dagua"))  # ≥ 1 MiB
        self.assertIn("AVISO", self.niveis("e.png", png(150, 150, enchimento=1_010_000), "marca_dagua"))  # entre MB e MiB

    def test_thumbs(self) -> None:
        self.assertNotIn("ERRO", self.niveis("a.png", png(3840, 2160), "thumb"))
        self.assertNotIn("ERRO", self.niveis("b.png", png(640, 360), "thumb"))
        self.assertIn("ERRO", self.niveis("c.png", png(639, 360), "thumb"))
        self.assertIn("AVISO", self.niveis("d.bmp", bmp(1280, 720), "thumb"))  # a página cita JPG e PNG
        self.assertNotIn("ERRO", self.niveis("e.png", png(2160, 3840), "thumb_short"))
        self.assertIn("ERRO", self.niveis("f.png", png(360, 639), "thumb_short"))

    def test_cli_pasta(self) -> None:
        for nome, dados in (("avatar-800.png", png(800, 800)), ("banner-2560x1440.png", png(2560, 1440)),
                            ("banner-2560x1440-guia.png", png(10, 10)), ("marca-dagua-150.png", png(150, 150, True)),
                            ("thumb-modelo-1.png", png(3840, 2160))):
            with open(os.path.join(self.tmp.name, nome), "wb") as f:
                f.write(dados)
        pares = ca.achar_na_pasta(self.tmp.name)
        self.assertEqual(sorted(t for _, t in pares), ["avatar", "banner", "marca_dagua", "thumb"])
        r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "conferir_ativos.py"), "--pasta", self.tmp.name],
                           capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "conferir_ativos.py")], capture_output=True,
                           text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    preparar_saida()
    unittest.main(verbosity=2)
