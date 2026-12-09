"""Confere foto do perfil, banner, marca d'água e thumbs contra as regras oficiais do YouTube.

Uso:
  python -I conferir_ativos.py --avatar avatar.png --banner banner.png --marca-dagua marca.png --thumb t1.jpg
  python -I conferir_ativos.py --pasta marca/assets            (acha os arquivos pelo nome que o gerar_marca usa)
  python -I conferir_ativos.py --thumb-short capa-short.jpg --json resultado.json

O formato é lido pelo cabeçalho do arquivo, não pela extensão (PNG salvo como .jpg aparece como PNG).
Regras lidas em 08/12/2026 (support.google.com/youtube/answer/10456525 e /answer/72431). Reabra as páginas antes de
decidir com base nelas. "MB": a página não diz se é decimal ou binário; acima do limite binário é ERRO, entre os dois
é AVISO.
"""
from __future__ import annotations

import argparse
import glob
import math
import os
import struct
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import achado, num, preparar_saida, relatorio_achados, salvar_json  # noqa: E402

# área segura oficial: 1235×338 no tamanho mínimo de 2048×1152 (answer/10456525)
BANNER_MIN = (2048, 1152)
BANNER_SEGURA_MIN = (1235, 338)
BANNER_RECOMENDADO = (2560, 1440)
THUMB_RECOMENDADA = (3840, 2160)
THUMB_SHORT_RECOMENDADA = (2160, 3840)
MB = 1_000_000
MIB = 1_048_576
TIPOS = ("avatar", "banner", "marca_dagua", "thumb", "thumb_short")


# --------------------------------------------------------------------------------------------- leitura do cabeçalho

def _png(b: bytes) -> dict[str, Any]:
    largura, altura = struct.unpack(">II", b[16:24])
    tipo_cor = b[25] if len(b) > 25 else None
    fim_cabecalho = b.find(b"IDAT")
    antes = b[:fim_cabecalho] if fim_cabecalho >= 0 else b
    animado = b"acTL" in antes  # PNG animado declara o acTL antes dos dados
    transparencia = tipo_cor in (4, 6) or b"tRNS" in antes  # canal alfa, ou cor transparente na paleta
    return {"formato": "PNG", "largura": largura, "altura": altura, "animado": animado, "transparencia": transparencia}


_SOF = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def _jpeg(b: bytes) -> dict[str, Any]:
    i = 2
    while i < len(b) - 1:
        if b[i] != 0xFF:
            raise ValueError("JPEG sem marcador onde era esperado")
        while i < len(b) and b[i] == 0xFF:  # bytes de preenchimento
            i += 1
        if i >= len(b):
            break
        marcador = b[i]
        i += 1
        if marcador in (0xD8, 0x01) or 0xD0 <= marcador <= 0xD7:  # sem tamanho
            continue
        if marcador == 0xD9:
            break
        tamanho = struct.unpack(">H", b[i:i + 2])[0]
        if marcador in _SOF:
            altura, largura = struct.unpack(">HH", b[i + 3:i + 7])
            return {"formato": "JPEG", "largura": largura, "altura": altura, "animado": False, "transparencia": False}
        i += tamanho
    raise ValueError("JPEG sem quadro (SOF)")


def _gif(b: bytes) -> dict[str, Any]:
    largura, altura = struct.unpack("<HH", b[6:10])
    quadros, i = 0, 13
    if b[10] & 0x80:
        i += 3 * 2 ** ((b[10] & 0x07) + 1)
    transparencia = False
    while i < len(b):
        bloco = b[i]
        if bloco == 0x3B:  # fim
            break
        if bloco == 0x21:  # extensão: rótulo + sub-blocos
            if i + 1 < len(b) and b[i + 1] == 0xF9 and i + 3 < len(b) and b[i + 3] & 0x01:
                transparencia = True
            i += 2
        elif bloco == 0x2C:  # imagem: descritor de 9 bytes, tabela local, código mínimo, sub-blocos
            quadros += 1
            pacote = b[i + 9] if i + 9 < len(b) else 0
            i += 10
            if pacote & 0x80:
                i += 3 * 2 ** ((pacote & 0x07) + 1)
            i += 1
        else:
            break
        while i < len(b) and b[i] != 0:  # sub-blocos até o tamanho 0
            i += b[i] + 1
        i += 1
    return {"formato": "GIF", "largura": largura, "altura": altura, "animado": quadros > 1,
            "transparencia": transparencia}


def _bmp(b: bytes) -> dict[str, Any]:
    tamanho_dib = struct.unpack("<I", b[14:18])[0]
    if tamanho_dib == 12:
        largura, altura = struct.unpack("<HH", b[18:22])
    else:
        largura, altura = struct.unpack("<ii", b[18:26])
    return {"formato": "BMP", "largura": abs(largura), "altura": abs(altura), "animado": False, "transparencia": None}


def _webp(b: bytes) -> dict[str, Any]:
    pedaco = b[12:16]
    if pedaco == b"VP8 ":
        largura, altura = struct.unpack("<HH", b[26:30])
        largura, altura, animado = largura & 0x3FFF, altura & 0x3FFF, False
    elif pedaco == b"VP8L":
        bits = struct.unpack("<I", b[21:25])[0]
        largura, altura, animado = (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1, False
    elif pedaco == b"VP8X":
        largura = int.from_bytes(b[24:27], "little") + 1
        altura = int.from_bytes(b[27:30], "little") + 1
        animado = bool(b[20] & 0x02)
    else:
        raise ValueError("WebP de tipo desconhecido")
    return {"formato": "WEBP", "largura": largura, "altura": altura, "animado": animado, "transparencia": None}


def ler_imagem(caminho: str) -> dict[str, Any]:
    """Formato, dimensões, animação e transparência pelo cabeçalho, mais o peso em bytes. 'erro' quando não lê."""
    info: dict[str, Any] = {"arquivo": caminho, "formato": None, "largura": None, "altura": None, "animado": None,
                            "transparencia": None, "bytes": None, "erro": None}
    try:
        with open(caminho, "rb") as f:
            b = f.read()
    except OSError as e:
        info["erro"] = f"não abriu: {e}"
        return info
    info["bytes"] = len(b)
    try:
        if b.startswith(b"\x89PNG\r\n\x1a\n"):
            info.update(_png(b))
        elif b.startswith(b"\xff\xd8"):
            info.update(_jpeg(b))
        elif b[:6] in (b"GIF87a", b"GIF89a"):
            info.update(_gif(b))
        elif b.startswith(b"BM"):
            info.update(_bmp(b))
        elif b[:4] == b"RIFF" and b[8:12] == b"WEBP":
            info.update(_webp(b))
        else:
            info["erro"] = "formato não reconhecido (não é PNG, JPEG, GIF, BMP nem WebP)"
    except (ValueError, struct.error, IndexError) as e:
        info["erro"] = f"cabeçalho ilegível: {e}"
    return info


# ------------------------------------------------------------------------------------------------------- regras

def area_segura(largura: int, altura: int) -> tuple[int, int, int, int]:
    """Área segura do banner para o tamanho real, proporcional aos 1235×338 de 2048×1152 e centrada.
    Devolve (x0, y0, x1, y1), com x1 e y1 exclusivos, arredondando para dentro."""
    sx, sy = largura / BANNER_MIN[0], altura / BANNER_MIN[1]
    meia_l, meia_a = BANNER_SEGURA_MIN[0] * sx / 2, BANNER_SEGURA_MIN[1] * sy / 2
    cx, cy = largura / 2, altura / 2
    return math.ceil(cx - meia_l), math.ceil(cy - meia_a), math.floor(cx + meia_l), math.floor(cy + meia_a)


def _peso(info: dict[str, Any], limite_mb: float, campo: str, quanto: str) -> list[dict[str, str]]:
    b = info["bytes"] or 0
    if b > limite_mb * MIB:
        return [achado("ERRO", campo, f"{b / MB:.2f} MB: passa do limite oficial ({quanto} {limite_mb:g} MB)")]
    if b > limite_mb * MB:
        return [achado("AVISO", campo, f"{num(b)} bytes: entre {limite_mb:g} MB decimais e binários; reduza para "
                                       "garantir")]
    return []


def _proporcao(info: dict[str, Any], alvo: float, nome: str, campo: str) -> list[dict[str, str]]:
    real = info["largura"] / info["altura"]
    if abs(real - alvo) / alvo > 0.01:
        return [achado("AVISO", campo, f"proporção {info['largura']}×{info['altura']} não é {nome}")]
    return []


def conferir_info(info: dict[str, Any], tipo: str) -> list[dict[str, str]]:
    """Achados de uma imagem já lida (ler_imagem) para o tipo de ativo."""
    campo = f"{tipo}: {os.path.basename(info['arquivo'])}"
    if info["erro"]:
        return [achado("ERRO", campo, info["erro"])]
    a: list[dict[str, str]] = []
    w, h, fmt = info["largura"], info["altura"], info["formato"]
    dim = f"{w}×{h} {fmt}"
    if tipo == "avatar":
        if fmt not in ("JPEG", "PNG", "GIF", "BMP"):
            a.append(achado("ERRO", campo, f"{fmt}: a foto aceita JPG, GIF, BMP ou PNG"))
        if fmt == "GIF" and info["animado"]:
            a.append(achado("ERRO", campo, "GIF animado não é aceito na foto"))
        a += _peso(info, 15, campo, "até")
        if w != h:
            a.append(achado("AVISO", campo, f"{dim}: não é quadrada; o YouTube corta"))
        if min(w, h) < 98:
            a.append(achado("AVISO", campo, f"{dim}: menor que os 98×98 em que aparece; fica ampliada"))
        elif min(w, h) < 800:
            a.append(achado("INFO", campo, f"{dim}: o pacote usa 800×800 (escolha nossa, não regra oficial)"))
        a.append(achado("INFO", campo, "teste a leitura a 98 e a 48 px (folha_contato.py --modo avatar)"))
    elif tipo == "banner":
        if fmt not in ("JPEG", "PNG", "GIF", "BMP"):
            a.append(achado("AVISO", campo, f"{fmt}: formato não confirmado na página; prefira PNG ou JPG"))
        if w < BANNER_MIN[0] or h < BANNER_MIN[1]:
            a.append(achado("ERRO", campo, f"{dim}: abaixo do mínimo de 2048×1152"))
        a += _proporcao(info, 16 / 9, "16:9", campo)
        a += _peso(info, 6, campo, "até")
        x0, y0, x1, y1 = area_segura(w, h)
        a.append(achado("INFO", campo, f"área segura para texto e logo: x {x0}–{x1}, y {y0}–{y1} "
                                       f"({x1 - x0}×{y1 - y0}); fora dela pode sumir no celular"))
        if (w, h) != BANNER_RECOMENDADO:
            a.append(achado("INFO", campo, "2560×1440 é o tamanho recomendado (TV)"))
    elif tipo == "marca_dagua":
        if w < 150 or h < 150:
            a.append(achado("ERRO", campo, f"{dim}: abaixo do mínimo de 150×150"))
        if w != h:
            a.append(achado("ERRO", campo, f"{dim}: a marca d'água tem de ser quadrada"))
        b = info["bytes"] or 0
        if b >= MIB:
            a.append(achado("ERRO", campo, f"{b / MB:.2f} MB: tem de ter menos de 1 MB"))
        elif b >= MB:
            a.append(achado("AVISO", campo, f"{num(b)} bytes: perto de 1 MB; reduza para garantir"))
        if info["transparencia"] is False:
            a.append(achado("INFO", campo, "sem transparência: PNG transparente fica melhor sobre qualquer quadro"))
        a.append(achado("INFO", campo, "não aparece em vídeo marcado como feito para crianças"))
    elif tipo in ("thumb", "thumb_short"):
        if fmt not in ("JPEG", "PNG"):
            a.append(achado("AVISO", campo, f"{fmt}: a página cita JPG e PNG; prefira um dos dois"))
        if tipo == "thumb":
            if w < 640:
                a.append(achado("ERRO", campo, f"{dim}: largura abaixo do mínimo de 640"))
            a += _proporcao(info, 16 / 9, "16:9", campo)
            if (w, h) != THUMB_RECOMENDADA:
                a.append(achado("INFO", campo, f"{dim}: o recomendado para vídeo é 3840×2160"))
        else:
            if h < 640:
                a.append(achado("ERRO", campo, f"{dim}: altura abaixo do mínimo de 640"))
            a += _proporcao(info, 9 / 16, "9:16", campo)
            if (w, h) != THUMB_SHORT_RECOMENDADA:
                a.append(achado("INFO", campo, f"{dim}: o recomendado para Short é 2160×3840"))
        a += _peso(info, 50, campo, "no computador, até")
        if (info["bytes"] or 0) > 10 * MB:
            a.append(achado("INFO", campo, "acima de 10 MB: o envio por ferramenta de navegador de agente pode recusar"))
        a.append(achado("INFO", campo, "thumb própria exige canal verificado por telefone"))
    else:
        raise ValueError(f"tipo desconhecido: {tipo}")
    if not any(x["nivel"] in ("ERRO", "AVISO") for x in a):
        a.insert(0, achado("OK", campo, dim))
    return a


def conferir(caminho: str, tipo: str) -> list[dict[str, str]]:
    """Lê o arquivo e devolve os achados para o tipo (avatar, banner, marca_dagua, thumb, thumb_short)."""
    return conferir_info(ler_imagem(caminho), tipo)


def achar_na_pasta(pasta: str) -> list[tuple[str, str]]:
    """(caminho, tipo) pelos nomes que o gerar_marca.py grava. Ignora a versão do banner com a guia."""
    pares: list[tuple[str, str]] = []
    for caminho in sorted(glob.glob(os.path.join(pasta, "*"))):
        nome = os.path.basename(caminho).lower()
        if not nome.endswith((".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")) or "guia" in nome:
            continue
        if nome.startswith("avatar"):
            pares.append((caminho, "avatar"))
        elif nome.startswith("banner"):
            pares.append((caminho, "banner"))
        elif nome.startswith(("marca-dagua", "marca_dagua", "watermark")):
            pares.append((caminho, "marca_dagua"))
        elif nome.startswith(("thumb-short", "thumb_short")):
            pares.append((caminho, "thumb_short"))
        elif nome.startswith("thumb"):
            pares.append((caminho, "thumb"))
    return pares


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--avatar", action="append", default=[])
    p.add_argument("--banner", action="append", default=[])
    p.add_argument("--marca-dagua", action="append", default=[])
    p.add_argument("--thumb", action="append", default=[])
    p.add_argument("--thumb-short", action="append", default=[])
    p.add_argument("--pasta", help="confere os arquivos da pasta pelos nomes do gerar_marca.py")
    p.add_argument("--json", help="grava os achados neste arquivo JSON")
    a = p.parse_args()
    pares = [(c, "avatar") for c in a.avatar] + [(c, "banner") for c in a.banner] + \
            [(c, "marca_dagua") for c in a.marca_dagua] + [(c, "thumb") for c in a.thumb] + \
            [(c, "thumb_short") for c in a.thumb_short]
    if a.pasta:
        pares += achar_na_pasta(a.pasta)
    if not pares:
        p.error("informe ao menos um arquivo (--avatar, --banner, --marca-dagua, --thumb, --thumb-short) ou --pasta")
    achados: list[dict[str, str]] = []
    for caminho, tipo in pares:
        achados += conferir(caminho, tipo)
    texto, codigo = relatorio_achados(achados, "Conferência dos ativos de imagem")
    print(texto)
    print("\nRegras lidas em 08/12/2026 (answer/10456525 e answer/72431). Reabra as páginas antes de decidir.")
    if a.json:
        salvar_json(a.json, achados)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
