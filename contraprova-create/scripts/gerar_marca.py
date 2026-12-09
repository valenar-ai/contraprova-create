"""Gera o kit de marca de um canal a partir de um JSON: foto do perfil, banner (com e sem a guia da área segura),
marca d'água, thumbs-modelo e a prancha da marca. Só Pillow; as fontes vêm com a skill (Montserrat, OFL).

Uso:
  python -I gerar_marca.py --config marca/marca.json --saida marca/assets
  python -I gerar_marca.py --config marca/marca.json --saida marca/assets avatar banner

Ativos (sem nenhum = todos):
  avatar       avatar-800.png              foto do perfil 800×800; tudo dentro do círculo (o YouTube mostra redonda)
  banner       banner-2560x1440.png        texto e logo só dentro da área segura (answer/10456525)
  banner_guia  banner-2560x1440-guia.png   o mesmo banner com a área segura tracejada (para revisar; não envie)
  marca_dagua  marca-dagua-150.png         150×150, fundo transparente, marca clara com contorno escuro
  thumbs       thumb-modelo-<n>.jpg        3840×2160, JPEG 90, uma por item de "thumbs" (ou o nome em "arquivo")
  board        brand-board.png             prancha 1920×1080: cores, fontes, prévias a 98 e 48 px e as regras

Config (JSON em UTF-8; modelo pronto em assets/exemplos/marca.json):
  nome         nome do canal como deve aparecer (obrigatório)
  slogan       frase curta do banner e da prancha
  monograma    1 a 3 letras da foto do perfil e da marca d'água (padrão: as iniciais do nome)
  simbolo      null, ou o caminho de um PNG transparente que entra no lugar do monograma
  cores        fundo, superficie, texto, secundaria e destaque, em #RRGGBB
  fontes       titulo e texto (.otf ou .ttf). Se o arquivo não estiver no caminho dado, vale o de mesmo nome em
               assets/fonts da skill; se não estiver em nenhum dos dois, o programa para
  banner       {"linha_extra": "TEMA UM · TEMA DOIS"}: linha pequena embaixo do slogan (opcional)
  thumbs       lista de {"arquivo", "texto", "destaque", "selo"}. O texto sai como está (escreva em maiúsculas),
               em até 3 linhas que se ajustam sozinhas; o trecho "destaque" sai na cor de destaque (se não estiver
               no texto, vira uma linha a mais); "selo" é a etiqueta do canto (ex.: EP 01)
  selo_canto   superior-esquerdo, superior-direito ou inferior-esquerdo. O inferior direito é recusado: lá o
               YouTube desenha o carimbo de duração, e a thumb deixa esse canto vazio
Os caminhos relativos (simbolo e fontes) partem da pasta do config. Limites (caracteres): nome 80, slogan 160,
linha_extra 120, texto da thumb 100, destaque 60, selo 12. Texto longo diminui até caber; se a letra ficar pequena
para o celular, a conferência avisa.

Depois de gravar, confere foto, banner, marca d'água e thumbs com o conferir_ativos.py e mede o contraste WCAG 2 de
texto/fundo e destaque/fundo (AVISO abaixo de 4,5:1). Saída: 0 ok, 1 problema (config, gravação ou ERRO na
conferência), 2 uso errado.
"""
from __future__ import annotations

import argparse
import functools
import importlib.util
import itertools
import math
import os
import re
import struct
import sys
from typing import TYPE_CHECKING, Any, Callable, Iterator

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import (PASTA_ASSETS, achado, escrever_atomico, importar_pillow, ler_json, num,  # noqa: E402
                    preparar_saida, relatorio_achados, salvar_json, tabela_md)
from conferir_ativos import area_segura, conferir, ler_imagem  # noqa: E402

if TYPE_CHECKING:
    from PIL.Image import Image as Imagem
    from PIL.ImageDraw import ImageDraw as Desenho
    from PIL.ImageFont import FreeTypeFont

RGB = tuple[int, int, int]
Caixa = tuple[int, int, int, int]

# ------------------------------------------------------------------------------------------------------- constantes

ATIVOS = ("avatar", "banner", "banner_guia", "marca_dagua", "thumbs", "board")
ARQUIVOS = {"avatar": "avatar-800.png", "banner": "banner-2560x1440.png",
            "banner_guia": "banner-2560x1440-guia.png", "marca_dagua": "marca-dagua-150.png",
            "board": "brand-board.png"}
CANTOS = ("superior-esquerdo", "superior-direito", "inferior-esquerdo")
CANTO_PROIBIDO = "inferior-direito"
NOMES_CORES = ("fundo", "superficie", "texto", "secundaria", "destaque")
ROTULOS_CORES = {"fundo": "fundo", "superficie": "superfície", "texto": "texto", "secundaria": "secundária",
                 "destaque": "destaque"}
CORES_PADRAO = {"fundo": "#14171C", "superficie": "#232830", "texto": "#F2F4F7", "secundaria": "#8E9AAB",
                "destaque": "#FFB000"}
FONTES_PADRAO = {"titulo": "fonts/Montserrat-Black.otf", "texto": "fonts/Montserrat-Bold.otf"}
THUMB_PADRAO = {"texto": "TEXTO CURTO AQUI", "destaque": "AQUI", "selo": "EP 01"}
LIMITES = {"nome": 80, "slogan": 160, "linha_extra": 120, "texto": 100, "destaque": 60, "selo": 12}  # caracteres
REGRAS = ("selo nunca no canto inferior direito", "número em texto só com fonte")

AVATAR = 800
BANNER = (2560, 1440)
MARCA_DAGUA = 150
THUMB = (3840, 2160)
BOARD = (1920, 1080)
COR_GUIA = (255, 45, 85)          # #FF2D55
TEMA_CLARO = (255, 255, 255)      # fundo do YouTube no tema claro
TEMA_ESCURO = (15, 15, 15)        # #0F0F0F, fundo do YouTube no tema escuro
CANTO_DURACAO = (0.18, 0.12)      # largura e altura (frações) do canto do carimbo de duração, que fica vazio
MARGEM_THUMB = 0.055              # fração da largura: 5,5% dos lados e 9,8% em cima e embaixo (mínimo: 5%)
TEXTO_THUMB_PEQUENO = 0.09        # letra abaixo desta fração da altura fica com ~12 px numa thumb de feed (246)
NOME_BANNER_PEQUENO = 80          # px de letra do nome no banner; abaixo, no celular fica com menos de 20 px
CONTRASTE_MIN = 4.5               # WCAG 2, texto normal
SUPER = 4                         # supersampling das formas (o ImageDraw não suaviza bordas)


# ------------------------------------------------------------------------------------------------------------ cores

def cor(hexa: str) -> RGB:
    """'#RRGGBB' (ou '#RGB') → (r, g, b). Outro formato → ValueError."""
    if not isinstance(hexa, str):
        raise ValueError(f"cor {hexa!r}: use texto no formato #RRGGBB")
    h = hexa.strip().removeprefix("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or any(c not in "0123456789abcdefABCDEF" for c in h):
        raise ValueError(f"cor {hexa!r}: use o formato #RRGGBB")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _linear(canal: int) -> float:
    c = canal / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminancia(rgb: RGB) -> float:
    """Luminância relativa (WCAG 2.x), de 0 (preto) a 1 (branco)."""
    r, g, b = (_linear(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(c1: RGB, c2: RGB) -> float:
    """Razão de contraste WCAG 2.x entre duas cores: de 1,0 (iguais) a 21,0 (preto e branco)."""
    claro, escuro = sorted((luminancia(c1), luminancia(c2)), reverse=True)
    return (claro + 0.05) / (escuro + 0.05)


def _misturar(a: RGB, b: RGB, t: float) -> RGB:
    """Cor entre a (t=0) e b (t=1)."""
    return (round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t), round(a[2] + (b[2] - a[2]) * t))


def _cores(cfg: dict[str, Any]) -> dict[str, RGB]:
    return {nome: cor(valor) for nome, valor in cfg["cores"].items()}


def _mais_legivel(fundo: RGB, *opcoes: RGB) -> RGB:
    """Das opções, a de maior contraste sobre o fundo."""
    return max(opcoes, key=lambda c: contraste(c, fundo))


# ----------------------------------------------------------------------------------------------------------- config

class ErroConfig(ValueError):
    """Problema no config da marca. A mensagem diz o campo e o que fazer."""


def _texto(obj: dict[str, Any], chave: str, rotulo: str, *, obrigatorio: bool = False) -> str:
    valor = obj.get(chave)
    if valor is None:
        valor = ""
    if isinstance(valor, bool) or not isinstance(valor, (str, int, float)):
        raise ErroConfig(f"{rotulo}: tem de ser texto")
    texto = " ".join(str(valor).split())
    if obrigatorio and not texto:
        raise ErroConfig(f"{rotulo}: campo obrigatório, não pode ficar vazio")
    limite = LIMITES.get(chave)
    if limite and len(texto) > limite:
        raise ErroConfig(f"{rotulo}: {len(texto)} caracteres; use até {limite} (precisa caber e ler na imagem)")
    return texto


def iniciais(nome: str) -> str:
    """Até duas iniciais do nome, sem de/da/do/e: 'Canal Exemplo' → 'CE'."""
    curtas = {"de", "da", "do", "das", "dos", "e", "o", "a", "the", "of"}
    palavras = [p for p in re.split(r"[\s\-_.]+", nome) if p and p.lower() not in curtas]
    letras = "".join(p[0] for p in palavras[:2] if p[0].isalnum()).upper()
    return letras or nome.strip()[:1].upper()


def resolver_fonte(valor: Any, pasta: str, papel: str) -> str:
    """Caminho absoluto da fonte: o dado (relativo à pasta do config) ou, se não existir, o arquivo de mesmo nome em
    assets/fonts da skill. Nenhum dos dois → ErroConfig."""
    if not isinstance(valor, str) or not valor.strip():
        raise ErroConfig(f"fontes.{papel}: informe o arquivo da fonte (.otf ou .ttf)")
    valor = valor.strip()
    dado = valor if os.path.isabs(valor) else os.path.join(pasta, valor)
    reserva = os.path.join(PASTA_ASSETS, "fonts", os.path.basename(valor))
    for candidato in (dado, reserva):
        if os.path.isfile(candidato):
            caminho = os.path.abspath(candidato)
            _conferir_fonte(caminho, papel)
            return caminho
    raise ErroConfig(f"fontes.{papel}: {os.path.basename(valor)} não está em {os.path.abspath(dado)} nem em "
                     f"{reserva}. Copie a fonte para um dos dois ou corrija o caminho no config")


def _conferir_fonte(caminho: str, papel: str) -> None:
    if importlib.util.find_spec("PIL") is None:  # sem Pillow o main para antes de desenhar
        return
    _, _, ImageFont = importar_pillow()
    try:
        ImageFont.truetype(caminho, 24)
    except OSError as e:
        raise ErroConfig(f"fontes.{papel}: {os.path.basename(caminho)} não abre como fonte ({e})") from None


def _conferir_simbolo(caminho: str) -> None:
    if importlib.util.find_spec("PIL") is None:
        return
    Image, _, _ = importar_pillow()
    try:
        with Image.open(caminho) as im:
            im.load()
    except (OSError, ValueError, SyntaxError) as e:
        raise ErroConfig(f"simbolo: {os.path.basename(caminho)} não abre como imagem ({e})") from None


def normalizar_config(bruto: dict[str, Any], pasta: str) -> dict[str, Any]:
    """Confere o config já lido, completa o que falta com o padrão e resolve os caminhos a partir de pasta."""
    cfg: dict[str, Any] = {"nome": _texto(bruto, "nome", "nome", obrigatorio=True)}
    cfg["slogan"] = _texto(bruto, "slogan", "slogan")
    monograma = _texto(bruto, "monograma", "monograma") or iniciais(cfg["nome"])
    if not 1 <= len(monograma) <= 3:
        raise ErroConfig(f"monograma {monograma!r}: use de 1 a 3 letras (precisa ler a 48 px)")
    cfg["monograma"] = monograma

    cores = bruto.get("cores") or {}
    if not isinstance(cores, dict):
        raise ErroConfig("cores: tem de ser um objeto com " + ", ".join(NOMES_CORES))
    cfg["cores"] = {}
    for nome in NOMES_CORES:
        try:
            r, g, b = cor(cores.get(nome, CORES_PADRAO[nome]))
        except ValueError as e:
            raise ErroConfig(f"cores.{nome}: {e}") from None
        cfg["cores"][nome] = f"#{r:02X}{g:02X}{b:02X}"

    fontes = bruto.get("fontes") or {}
    if not isinstance(fontes, dict):
        raise ErroConfig('fontes: tem de ser um objeto {"titulo": ..., "texto": ...}')
    cfg["fontes"] = {papel: resolver_fonte(fontes.get(papel, padrao), pasta, papel)
                     for papel, padrao in FONTES_PADRAO.items()}

    simbolo = bruto.get("simbolo")
    if simbolo in (None, ""):
        cfg["simbolo"] = None
    elif not isinstance(simbolo, str):
        raise ErroConfig("simbolo: use null ou o caminho de um PNG transparente")
    else:
        caminho = simbolo if os.path.isabs(simbolo) else os.path.join(pasta, simbolo)
        if not os.path.isfile(caminho):
            raise ErroConfig(f"simbolo: arquivo não encontrado: {os.path.abspath(caminho)}")
        _conferir_simbolo(caminho)
        cfg["simbolo"] = os.path.abspath(caminho)

    banner = bruto.get("banner") or {}
    if not isinstance(banner, dict):
        raise ErroConfig('banner: tem de ser um objeto {"linha_extra": ...}')
    cfg["banner"] = {"linha_extra": _texto(banner, "linha_extra", "banner.linha_extra")}

    canto = str(bruto.get("selo_canto") or CANTOS[0]).strip().lower().replace("_", "-").replace(" ", "-")
    if canto == CANTO_PROIBIDO:
        raise ErroConfig("selo_canto inferior-direito: o canto inferior direito é do carimbo de duração. "
                         f"Use {', '.join(CANTOS)}")
    if canto not in CANTOS:
        raise ErroConfig(f"selo_canto {canto!r}: use {', '.join(CANTOS)}")
    cfg["selo_canto"] = canto

    lista = bruto.get("thumbs")
    if lista in (None, []):
        lista = [dict(THUMB_PADRAO)]
    if not isinstance(lista, list):
        raise ErroConfig('thumbs: tem de ser uma lista de {"arquivo", "texto", "destaque", "selo"}')
    cfg["thumbs"] = []
    vistos: set[str] = set()
    for i, item in enumerate(lista, 1):
        if not isinstance(item, dict):
            raise ErroConfig(f"thumbs[{i}]: tem de ser um objeto")
        arquivo = item.get("arquivo") or f"thumb-modelo-{i}.jpg"
        if not isinstance(arquivo, str) or os.path.basename(arquivo) != arquivo or arquivo.startswith("."):
            raise ErroConfig(f"thumbs[{i}].arquivo {arquivo!r}: só o nome do arquivo, sem pasta")
        if not arquivo.lower().endswith((".jpg", ".jpeg")):
            raise ErroConfig(f"thumbs[{i}].arquivo {arquivo!r}: a thumb sai em JPEG; termine o nome em .jpg")
        if arquivo.lower() in vistos:
            raise ErroConfig(f"thumbs[{i}].arquivo {arquivo!r}: nome repetido")
        vistos.add(arquivo.lower())
        cfg["thumbs"].append({"arquivo": arquivo,
                              "texto": _texto(item, "texto", f"thumbs[{i}].texto", obrigatorio=True),
                              "destaque": _texto(item, "destaque", f"thumbs[{i}].destaque"),
                              "selo": _texto(item, "selo", f"thumbs[{i}].selo")})
    return cfg


def ler_config(caminho: str) -> dict[str, Any]:
    """Lê o JSON da marca, confere os campos e resolve os caminhos. Problema → ErroConfig com a explicação."""
    try:
        bruto = ler_json(caminho)
    except FileNotFoundError:
        raise ErroConfig(f"config não encontrado: {os.path.abspath(caminho)}") from None
    except (OSError, ValueError) as e:  # JSON inválido e texto fora do UTF-8 também são ValueError
        raise ErroConfig(f"config ilegível ({caminho}): {e}") from None
    if not isinstance(bruto, dict):
        raise ErroConfig("o config tem de ser um objeto JSON: { ... }")
    return normalizar_config(bruto, os.path.dirname(os.path.abspath(caminho)))


# ----------------------------------------------------------------------------------------------------------- texto

@functools.lru_cache(maxsize=512)
def _fonte(caminho: str, tamanho: int) -> FreeTypeFont:
    _, _, ImageFont = importar_pillow()
    return ImageFont.truetype(caminho, max(1, int(tamanho)))


def _caixa(fonte: FreeTypeFont, texto: str) -> Caixa:
    """Caixa do texto com a origem na linha de base, à esquerda (âncora "ls"). Na horizontal o Pillow junta o avanço e
    a tinta; na vertical é a tinta (negativo = acima da linha de base)."""
    x0, y0, x1, y1 = fonte.getbbox(texto, anchor="ls")
    return int(x0), int(y0), int(x1), int(y1)


def _largura(fonte: FreeTypeFont, texto: str) -> int:
    x0, _, x1, _ = _caixa(fonte, texto)
    return x1 - min(x0, 0)


def _altura_maiuscula(fonte: FreeTypeFont) -> int:
    return -_caixa(fonte, "H")[1]


def _caixa_tinta(fonte: FreeTypeFont, texto: str) -> Caixa:
    """Caixa exata da tinta (sem o avanço), com a origem na linha de base. Texto sem tinta → (0, 0, 0, 0)."""
    Image, ImageDraw, _ = importar_pillow()
    x0, y0, x1, y1 = _caixa(fonte, texto)
    folga = 4
    tela = Image.new("L", (x1 - x0 + 2 * folga, y1 - y0 + 2 * folga), 0)
    ImageDraw.Draw(tela).text((folga - x0, folga - y0), texto, font=fonte, fill=255, anchor="ls")
    tinta = tela.getbbox()
    if tinta is None:
        return 0, 0, 0, 0
    dx, dy = x0 - folga, y0 - folga
    return tinta[0] + dx, tinta[1] + dy, tinta[2] + dx, tinta[3] + dy


def ajustar_fonte(texto: str, caminho_fonte: str, largura_max: int, tamanho_max: int,
                  tamanho_min: int = 12) -> FreeTypeFont:
    """A maior fonte, de tamanho_max para baixo, em que o texto cabe em largura_max px. Se nem tamanho_min couber,
    devolve tamanho_min: aí é o texto que precisa encurtar."""
    tamanho_min = max(1, min(tamanho_min, tamanho_max))

    def cabe(tamanho: int) -> bool:
        return _largura(_fonte(caminho_fonte, tamanho), texto) <= largura_max

    if cabe(tamanho_max):
        return _fonte(caminho_fonte, tamanho_max)
    if not cabe(tamanho_min):
        return _fonte(caminho_fonte, tamanho_min)
    cabe_sim, cabe_nao = tamanho_min, tamanho_max
    while cabe_nao - cabe_sim > 1:
        meio = (cabe_sim + cabe_nao) // 2
        if cabe(meio):
            cabe_sim = meio
        else:
            cabe_nao = meio
    return _fonte(caminho_fonte, cabe_sim)


def _largura_espacada(fonte: FreeTypeFont, texto: str, espaco: float) -> float:
    """Largura do texto com espaço extra entre as letras (o Pillow não tem entreletra)."""
    return sum(fonte.getlength(c) for c in texto) + espaco * max(len(texto) - 1, 0)


def _caixa_espacada(fonte: FreeTypeFont, texto: str, espaco: float) -> Caixa:
    """Como _caixa, para o texto com espaço extra entre as letras."""
    x, esquerda, topo, base, direita = 0.0, 0, 0, 0, 0.0
    for i, letra in enumerate(texto):
        x0, y0, x1, y1 = _caixa(fonte, letra)
        if i == 0:
            esquerda = min(x0, 0)
        topo, base, direita = min(topo, y0), max(base, y1), max(direita, x + x1)
        x += fonte.getlength(letra) + espaco
    return esquerda, topo, math.ceil(direita), base


def _ajustar_espacado(texto: str, caminho_fonte: str, largura_max: int, tamanho_max: int, tamanho_min: int,
                      espaco_rel: float) -> tuple[FreeTypeFont, float]:
    """A maior fonte (e o entreletra, proporcional ao tamanho) em que o texto espaçado cabe em largura_max."""
    for tamanho in range(tamanho_max, tamanho_min - 1, -1):
        fonte = _fonte(caminho_fonte, tamanho)
        if _largura_espacada(fonte, texto, espaco_rel * tamanho) <= largura_max:
            return fonte, espaco_rel * tamanho
    return _fonte(caminho_fonte, tamanho_min), espaco_rel * tamanho_min


def _texto_espacado(desenho: Desenho, x: float, base: float, texto: str, fonte: FreeTypeFont, espaco: float,
                    cor_de: Callable[[str], RGB]) -> None:
    for letra in texto:
        desenho.text((x, base), letra, font=fonte, fill=cor_de(letra), anchor="ls")
        x += fonte.getlength(letra) + espaco


# ----------------------------------------------------------------------------------------------------------- formas

def _mascara(tamanho: tuple[int, int], forma: str = "retangulo", raio: float = 0, escala: int = SUPER) -> Imagem:
    """Máscara L de borda suave: desenhada escala× maior e reduzida. forma: 'retangulo' (cantos com raio) ou
    'elipse'."""
    Image, ImageDraw, _ = importar_pillow()
    w, h = max(1, tamanho[0]), max(1, tamanho[1])
    grande = Image.new("L", (w * escala, h * escala), 0)
    d = ImageDraw.Draw(grande)
    caixa = (0, 0, w * escala - 1, h * escala - 1)
    if forma == "elipse":
        d.ellipse(caixa, fill=255)
    else:
        d.rounded_rectangle(caixa, radius=raio * escala, fill=255)
    return grande.resize((w, h), Image.Resampling.LANCZOS) if escala > 1 else grande


def _preencher(img: Imagem, caixa: Caixa, rgb: RGB, *, forma: str = "retangulo", raio: float = 0) -> None:
    x0, y0, x1, y1 = caixa
    img.paste(rgb, (x0, y0, x1, y1), _mascara((x1 - x0, y1 - y0), forma, raio))


def _contorno(img: Imagem, caixa: Caixa, rgb: RGB, largura: int, *, raio: float = 0) -> None:
    """Contorno suave de largura px, por dentro da caixa (retângulo de cantos arredondados)."""
    Image, ImageDraw, _ = importar_pillow()
    x0, y0, x1, y1 = caixa
    w, h, e = x1 - x0, y1 - y0, SUPER
    grande = Image.new("L", (w * e, h * e), 0)
    d = ImageDraw.Draw(grande)
    d.rounded_rectangle((0, 0, w * e - 1, h * e - 1), radius=raio * e, fill=255)
    d.rounded_rectangle((largura * e, largura * e, (w - largura) * e - 1, (h - largura) * e - 1),
                        radius=max(0.0, raio - largura) * e, fill=0)
    img.paste(rgb, (x0, y0, x1, y1), grande.resize((w, h), Image.Resampling.LANCZOS))


def _solido(tamanho: tuple[int, int], rgb: RGB, alfa: Imagem) -> Imagem:
    """Camada RGBA de uma cor só, com a máscara como alfa. Desenhar texto suavizado direto numa camada transparente
    escurece a borda; montar a camada assim não."""
    Image, _, _ = importar_pillow()
    camada = Image.new("RGBA", tamanho, (*rgb, 0))
    camada.putalpha(alfa)
    return camada


def _em_circulo(img: Imagem, lado: int) -> Imagem:
    """A imagem reduzida a lado×lado (LANCZOS, como no navegador) e recortada em círculo suave, em RGBA."""
    Image, _, _ = importar_pillow()
    from PIL import ImageChops  # noqa: PLC0415  (o Pillow já foi confirmado acima)
    pequena = img.convert("RGBA").resize((lado, lado), Image.Resampling.LANCZOS, reducing_gap=3.0)
    pequena.putalpha(ImageChops.multiply(pequena.getchannel("A"), _mascara((lado, lado), "elipse")))
    return pequena


def _conter(img: Imagem, largura: int, altura: int) -> Imagem:
    Image, _, _ = importar_pillow()
    escala = min(largura / img.width, altura / img.height)
    return img.resize((max(1, round(img.width * escala)), max(1, round(img.height * escala))),
                      Image.Resampling.LANCZOS)


def _suave(a: float, b: float, x: float) -> float:
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------------------------------------- símbolo da marca

@functools.lru_cache(maxsize=8)
def _simbolo(caminho: str) -> Imagem:
    """O PNG do símbolo em RGBA, sem as bordas transparentes. Não altere a imagem devolvida (fica em cache)."""
    Image, _, _ = importar_pillow()
    with Image.open(caminho) as im:
        rgba = im.convert("RGBA")
    caixa = rgba.getchannel("A").getbbox()
    return rgba.crop(caixa) if caixa else rgba


def _mascaras_monograma(cfg: dict[str, Any], lado: int, largura_rel: float) -> tuple[Imagem, Imagem]:
    """Máscaras L (lado×lado) das letras do monograma e da barra embaixo delas, o conjunto centrado."""
    Image, ImageDraw, _ = importar_pillow()
    texto, caminho = cfg["monograma"], cfg["fontes"]["titulo"]
    x0, y0, x1, y1 = _caixa_tinta(_fonte(caminho, 400), texto)
    escala = min(largura_rel * lado / max(x1 - x0, 1), 0.36 * lado / max(y1 - y0, 1))
    fonte = _fonte(caminho, max(6, round(400 * escala)))
    x0, y0, x1, y1 = _caixa_tinta(fonte, texto)
    largura, altura = x1 - x0, y1 - y0
    barra_l = round(min(max(largura * 0.46, 0.2 * lado), 0.34 * lado))
    barra_a = max(2, round(0.052 * lado))
    vao = round(0.066 * lado)
    topo = (lado - (altura + vao + barra_a)) / 2 - 0.012 * lado  # um pouco acima do centro: centro ótico
    letras = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(letras).text(((lado - largura) / 2 - x0, topo - y0), texto, font=fonte, fill=255, anchor="ls")
    barra = Image.new("L", (lado, lado), 0)
    bx0, by0 = round((lado - barra_l) / 2), round(topo + altura + vao)
    ImageDraw.Draw(barra).rounded_rectangle((bx0, by0, bx0 + barra_l, by0 + barra_a), radius=barra_a / 2, fill=255)
    return letras, barra


def _emblema(cfg: dict[str, Any], lado: int, *, disco: bool, escala: int = SUPER,
             largura_rel: float = 0.6) -> Imagem:
    """O símbolo da marca num quadrado transparente (RGBA) de lado px: o PNG do config ou o monograma com a barra de
    destaque (largura_rel = largura das letras / lado). disco=True põe um círculo na cor de superfície atrás (para
    usar sobre o fundo)."""
    Image, ImageDraw, _ = importar_pillow()
    c = _cores(cfg)
    s = lado * escala
    camada = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    if disco:
        circulo = Image.new("L", (s, s), 0)
        ImageDraw.Draw(circulo).ellipse((0, 0, s - 1, s - 1), fill=255)
        camada.alpha_composite(_solido((s, s), c["superficie"], circulo))
    if cfg["simbolo"]:
        simbolo = _conter(_simbolo(cfg["simbolo"]), round(s * 0.62), round(s * 0.62))
        camada.alpha_composite(simbolo, ((s - simbolo.width) // 2, (s - simbolo.height) // 2))
    else:
        letras, barra = _mascaras_monograma(cfg, s, largura_rel)
        camada.alpha_composite(_solido((s, s), c["texto"], letras))
        camada.alpha_composite(_solido((s, s), c["destaque"], barra))
    return camada.resize((lado, lado), Image.Resampling.LANCZOS) if escala > 1 else camada


# ------------------------------------------------------------------------------------------------ foto e marca d'água

def desenhar_avatar(cfg: dict[str, Any]) -> Imagem:
    """Foto do perfil 800×800, opaca. O símbolo fica no miolo do círculo inscrito (o YouTube mostra a foto redonda)
    e é grande o bastante para ler a 98 e a 48 px."""
    Image, _, _ = importar_pillow()
    img = Image.new("RGB", (AVATAR, AVATAR), _cores(cfg)["fundo"])
    marca = _emblema(cfg, AVATAR, disco=False, escala=2, largura_rel=0.64)
    img.paste(marca, (0, 0), marca)
    return img


def desenhar_marca_dagua(cfg: dict[str, Any]) -> Imagem:
    """Marca d'água 150×150 RGBA: símbolo ou monograma claro, com contorno e sombra escuros suaves (lê sobre qualquer
    quadro), fundo transparente."""
    Image, _, _ = importar_pillow()
    from PIL import ImageChops, ImageFilter  # noqa: PLC0415
    c = _cores(cfg)
    s = MARCA_DAGUA * SUPER
    if cfg["simbolo"]:
        simbolo = _conter(_simbolo(cfg["simbolo"]), round(s * 0.76), round(s * 0.76))
        forma = Image.new("L", (s, s), 0)
        forma.paste(simbolo.getchannel("A"), ((s - simbolo.width) // 2, (s - simbolo.height) // 2))
    else:
        letras, barra = _mascaras_monograma(cfg, s, 0.74)
        forma = ImageChops.lighter(letras, barra)
    claro = c["texto"] if luminancia(c["texto"]) >= 0.6 else (255, 255, 255)
    escuro = c["fundo"] if luminancia(c["fundo"]) <= 0.05 else (0, 0, 0)
    contorno = forma.filter(ImageFilter.GaussianBlur(s * 0.016)).point(lambda v: min(255, v * 3))
    sombra = Image.new("L", (s, s), 0)
    sombra.paste(forma.filter(ImageFilter.GaussianBlur(s * 0.035)), (0, round(s * 0.02)))
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    img.alpha_composite(_solido((s, s), escuro, sombra.point(lambda v: round(v * 0.55))))
    img.alpha_composite(_solido((s, s), escuro, contorno.point(lambda v: round(v * 0.8))))
    img.alpha_composite(_solido((s, s), claro, forma))
    img = img.resize((MARCA_DAGUA, MARCA_DAGUA), Image.Resampling.LANCZOS)
    img.putalpha(img.getchannel("A").point(lambda v: 0 if v < 3 else v))  # fundo transparente de verdade
    return img


# ----------------------------------------------------------------------------------------------------------- banner

def desenhar_fundo_banner(cfg: dict[str, Any]) -> Imagem:
    """Só o fundo do banner, sem texto nem logo: a cor de fundo e uma grade de pontos discreta que se apaga perto do
    centro. Sem degradê: em 8 bits, degradê escuro vira anéis visíveis (e ruído para disfarçar pesa no PNG)."""
    Image, _, _ = importar_pillow()
    c = _cores(cfg)
    w, h = BANNER
    img = Image.new("RGB", BANNER, c["fundo"])
    passo, diametro = 44, 6
    ponto = _mascara((diametro, diametro), "elipse")
    for y in range(passo // 2, h, passo):
        for x in range(passo // 2, w, passo):
            distancia = math.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) / math.sqrt(2)
            tom = _misturar(c["fundo"], c["texto"], 0.03 + 0.08 * _suave(0.2, 0.95, distancia))
            x0, y0 = x - diametro // 2, y - diametro // 2
            img.paste(tom, (x0, y0, x0 + diametro, y0 + diametro), ponto)
    return img


def _duas_linhas(texto: str, caminho: str, largura: int, tamanho_max: int) -> tuple[list[str], FreeTypeFont] | None:
    """A divisão do texto em duas linhas que deixa a letra maior (e as linhas parecidas). None se for uma palavra."""
    palavras = texto.split()
    if len(palavras) < 2:
        return None
    referencia = _fonte(caminho, 100)
    melhor: tuple[tuple[int, int], list[str], FreeTypeFont] | None = None
    for corte in range(1, len(palavras)):
        partes = [" ".join(palavras[:corte]), " ".join(palavras[corte:])]
        maior = max(partes, key=lambda p: _largura(referencia, p))
        fonte = ajustar_fonte(maior, caminho, largura, tamanho_max, 8)
        nota = (fonte.size, -abs(len(partes[0]) - len(partes[1])))
        if melhor is None or nota > melhor[0]:
            melhor = (nota, partes, fonte)
    return (melhor[1], melhor[2]) if melhor else None


def _uma_ou_duas(texto: str, caminho: str, largura: int, tamanho_max: int,
                 bom: float) -> tuple[list[str], FreeTypeFont]:
    """O texto numa linha; em duas se, numa só, a letra ficar abaixo de bom × tamanho_max e em duas crescer 15%."""
    uma = ajustar_fonte(texto, caminho, largura, tamanho_max, 8)
    if uma.size >= bom * tamanho_max:
        return [texto], uma
    duas = _duas_linhas(texto, caminho, largura, max(8, round(tamanho_max * 0.85)))
    if duas and duas[1].size > uma.size * 1.15:
        return duas
    return [texto], uma


def _passo_linhas(fonte: FreeTypeFont, de_cima: str, de_baixo: str, minimo_em: float) -> float:
    """Distância entre as linhas de base de duas linhas do mesmo texto: minimo_em, ou mais se as letras se tocarem."""
    return max(minimo_em * fonte.size, _passo_minimo(fonte, de_cima, de_baixo) + 0.08 * fonte.size)


def _linhas_banner(cfg: dict[str, Any], c: dict[str, RGB], largura: int, escala: float) -> list[dict[str, Any]]:
    """As linhas de texto do banner (nome, slogan e linha extra), cada uma com a fonte e o passo desde a anterior."""
    titulo, texto = cfg["fontes"]["titulo"], cfg["fontes"]["texto"]
    linhas: list[dict[str, Any]] = []

    def juntar(campo: str, partes: list[str], fonte: FreeTypeFont, espaco: float, cor_de: Callable[[str], RGB],
               passo_primeira: float, minimo_em: float) -> None:
        for i, parte in enumerate(partes):
            passo = passo_primeira if i == 0 else _passo_linhas(fonte, partes[i - 1], parte, minimo_em)
            linhas.append({"campo": campo, "texto": parte, "fonte": fonte, "espaco": espaco, "cor_de": cor_de,
                           "passo": passo})

    def entre(de_cima: FreeTypeFont, de_baixo: FreeTypeFont, folga: float) -> float:
        return de_cima.getmetrics()[1] * 0.85 + _altura_maiuscula(de_cima) * folga + _altura_maiuscula(de_baixo)

    nome, f_nome = _uma_ou_duas(cfg["nome"], titulo, largura, max(8, round(150 * escala)), 0.64)
    juntar("nome", nome, f_nome, 0.0, lambda _l: c["texto"], 0.0, 1.0)
    anterior = f_nome
    if cfg["slogan"]:
        slogan, f_slogan = _uma_ou_duas(cfg["slogan"], texto, largura, max(8, round(54 * escala)), 0.78)
        juntar("slogan", slogan, f_slogan, 0.0, lambda _l: c["texto"], entre(anterior, f_slogan, 0.3), 1.25)
        anterior = f_slogan
    extra = cfg["banner"]["linha_extra"]
    if extra:
        f_extra, espaco = _ajustar_espacado(extra, texto, largura, max(8, round(30 * escala)), 8, 0.14)
        juntar("linha_extra", [extra], f_extra, espaco,
               lambda letra: c["destaque"] if letra in "·•|/" else c["secundaria"], entre(anterior, f_extra, 0.75),
               1.0)
    return linhas


def _layout_banner(cfg: dict[str, Any]) -> dict[str, Any]:
    """Posição de cada elemento do banner: emblema à esquerda e, à direita, nome, slogan e linha extra (nome e slogan
    quebram em duas linhas quando precisam). O grupo fica centrado na área segura, com folga; se o texto não couber
    na altura, tudo diminui até caber."""
    c = _cores(cfg)
    x0, y0, x1, y1 = area_segura(*BANNER)
    cx0, cy0, cx1, cy1 = x0 + 44, y0 + 30, x1 - 44, y1 - 30
    diametro = round((cy1 - cy0) * 0.84)
    vao = round(diametro * 0.2)
    largura = (cx1 - cx0) - diametro - vao
    linhas: list[dict[str, Any]] = []
    topo = fundo = 0.0
    for escala in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2):
        linhas = _linhas_banner(cfg, c, largura, escala)
        base = 0.0
        for linha in linhas:
            base += linha["passo"]
            linha["base_rel"] = base
            linha["caixa_rel"] = _caixa_espacada(linha["fonte"], linha["texto"], linha["espaco"])
        topo = min(linha["base_rel"] + linha["caixa_rel"][1] for linha in linhas)
        fundo = max(linha["base_rel"] + linha["caixa_rel"][3] for linha in linhas)
        if fundo - topo <= cy1 - cy0:
            break
    centro = (cy0 + cy1) / 2
    # o bloco das maiúsculas (do topo da 1ª linha à base da última) fica no centro do emblema; a tinta, na caixa
    desloc = centro - (linhas[-1]["base_rel"] - _altura_maiuscula(linhas[0]["fonte"])) / 2
    desloc = min(max(desloc, cy0 - topo), cy1 - fundo)
    grupo = diametro + vao + max(linha["caixa_rel"][2] for linha in linhas)
    esquerda = round(cx0 + (cx1 - cx0 - grupo) / 2)
    emblema = (esquerda, round(centro - diametro / 2), esquerda + diametro, round(centro - diametro / 2) + diametro)
    for linha in linhas:
        linha["x"] = esquerda + diametro + vao
        linha["base"] = round(desloc + linha["base_rel"])
        bx0, by0, bx1, by1 = linha["caixa_rel"]
        linha["caixa"] = (linha["x"] + bx0, linha["base"] + by0, linha["x"] + bx1, linha["base"] + by1)
    return {"emblema": emblema, "linhas": linhas, "tamanho_nome": linhas[0]["fonte"].size}


def caixas_banner(cfg: dict[str, Any]) -> dict[str, Caixa]:
    """Caixas (x0, y0, x1, y1; x1 e y1 exclusivos) do emblema e de cada texto do banner, como desenhados."""
    lay = _layout_banner(cfg)
    caixas: dict[str, Caixa] = {"emblema": lay["emblema"]}
    for linha in lay["linhas"]:
        atual = caixas.get(linha["campo"])
        nova = linha["caixa"]
        caixas[linha["campo"]] = nova if atual is None else (min(atual[0], nova[0]), min(atual[1], nova[1]),
                                                             max(atual[2], nova[2]), max(atual[3], nova[3]))
    return caixas


def _tracejado(desenho: Desenho, caixa: Caixa, rgb: RGB, largura: int, traco: int, vao: int) -> None:
    """Retângulo tracejado por fora da caixa (o traço não cobre o que está dentro)."""
    x0, y0, x1, y1 = caixa[0] - largura, caixa[1] - largura, caixa[2] + largura, caixa[3] + largura
    for x in range(x0, x1, traco + vao):
        fim = min(x + traco, x1)
        desenho.rectangle((x, y0, fim - 1, y0 + largura - 1), fill=rgb)
        desenho.rectangle((x, y1 - largura, fim - 1, y1 - 1), fill=rgb)
    for y in range(y0, y1, traco + vao):
        fim = min(y + traco, y1)
        desenho.rectangle((x0, y, x0 + largura - 1, fim - 1), fill=rgb)
        desenho.rectangle((x1 - largura, y, x1 - 1, fim - 1), fill=rgb)


def _aplicar_guia(img: Imagem, cfg: dict[str, Any]) -> Imagem:
    """Contorno tracejado da área segura (#FF2D55) e o rótulo, por fora dela."""
    _, ImageDraw, _ = importar_pillow()
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = area_segura(*img.size)
    _tracejado(d, (x0, y0, x1, y1), COR_GUIA, 4, 28, 16)
    fonte = _fonte(cfg["fontes"]["texto"], 30)
    d.text((x0 - 4, y0 - 4 - 18), "área segura · answer/10456525", font=fonte, fill=COR_GUIA, anchor="ls")
    return img


def desenhar_banner(cfg: dict[str, Any], guia: bool) -> Imagem:
    """Banner 2560×1440: fundo com textura discreta e, só dentro da área segura, o emblema, o nome, o slogan e a
    linha extra. guia=True desenha o contorno da área segura (versão para revisar, não para enviar)."""
    _, ImageDraw, _ = importar_pillow()
    img = desenhar_fundo_banner(cfg)
    lay = _layout_banner(cfg)
    ex0, ey0, ex1, _ = lay["emblema"]
    marca = _emblema(cfg, ex1 - ex0, disco=True)
    img.paste(marca, (ex0, ey0), marca)
    d = ImageDraw.Draw(img)
    for linha in lay["linhas"]:
        if linha["espaco"]:
            _texto_espacado(d, linha["x"], linha["base"], linha["texto"], linha["fonte"], linha["espaco"],
                            linha["cor_de"])
        else:
            d.text((linha["x"], linha["base"]), linha["texto"], font=linha["fonte"], fill=linha["cor_de"](""),
                   anchor="ls")
    return _aplicar_guia(img, cfg) if guia else img


# ------------------------------------------------------------------------------------------------------------ thumb

def _achar(texto: str, trecho: str) -> tuple[int, int] | None:
    """Posição (início, fim) do trecho no texto; tenta sem diferenciar maiúsculas se não achar igual."""
    if not trecho:
        return None
    i = texto.find(trecho)
    if i < 0 and len(texto.casefold()) == len(texto) and len(trecho.casefold()) == len(trecho):
        i = texto.casefold().find(trecho.casefold())
    return (i, i + len(trecho)) if i >= 0 else None


def _quebras(palavras: list[str], max_linhas: int) -> Iterator[list[str]]:
    """Todas as formas de dividir as palavras, em ordem, em 1 a max_linhas linhas. Com muitas palavras, só a divisão
    em partes iguais (o texto já está longo demais para thumb)."""
    n = len(palavras)
    if n > 24:
        por_linha = math.ceil(n / max_linhas)
        yield [" ".join(palavras[i:i + por_linha]) for i in range(0, n, por_linha)]
        return
    for k in range(1, min(max_linhas, n) + 1):
        for cortes in itertools.combinations(range(1, n), k - 1):
            limites = (0, *cortes, n)
            yield [" ".join(palavras[limites[j]:limites[j + 1]]) for j in range(k)]


def _glifos(fonte: FreeTypeFont, linha: str) -> list[tuple[float, int, float, int]]:
    caixas = []
    for i, letra in enumerate(linha):
        if letra.isspace():
            continue
        x = fonte.getlength(linha[:i])
        g0, topo, g1, base = _caixa(fonte, letra)
        caixas.append((x + g0, topo, x + g1, base))
    return caixas


def _passo_minimo(fonte: FreeTypeFont, de_cima: str, de_baixo: str) -> float:
    """Menor distância entre as linhas de base em que nenhuma letra de cima toca a de baixo (Ç sobre Ã, por exemplo),
    comparando só as letras que se sobrepõem na horizontal."""
    pior = 0.0
    baixo = _glifos(fonte, de_baixo)
    for a0, _, a1, desce in _glifos(fonte, de_cima):
        for b0, sobe, b1, _ in baixo:
            if a0 < b1 and b0 < a1:
                pior = max(pior, desce - sobe)
    return pior


def _geometria(fonte: FreeTypeFont, linhas: list[str]) -> dict[str, float]:
    """Passo entre linhas (entrelinha justa, que só abre se acento e cedilha se encostarem), altura e largura."""
    tamanho = fonte.size
    passo = 0.98 * tamanho
    for de_cima, de_baixo in zip(linhas, linhas[1:]):
        passo = max(passo, _passo_minimo(fonte, de_cima, de_baixo) + 0.09 * tamanho)
    caixas = [_caixa(fonte, linha) for linha in linhas]
    sobe, desce = -caixas[0][1], caixas[-1][3]
    return {"passo": passo, "sobe": sobe, "altura": sobe + passo * (len(linhas) - 1) + desce,
            "largura": max(caixa[2] for caixa in caixas)}


def _destaque_inteiro(linhas: list[str], faixa: tuple[int, int] | None) -> bool:
    """True se o trecho de destaque (posições no texto com as linhas unidas por espaço) cabe numa linha só."""
    if faixa is None:
        return True
    inicio = 0
    for linha in linhas:
        fim = inicio + len(linha)
        if inicio <= faixa[0] and faixa[1] <= fim:
            return True
        inicio = fim + 1
    return False


def _bloco_texto(caminho_fonte: str, texto: str, destaque: str, zona: Caixa, tamanho_max: int,
                 piso: int, max_linhas: int = 3) -> dict[str, Any]:
    """Quebra e tamanho do texto da thumb: escolhe, entre todas as quebras em até max_linhas linhas, a que deixa a
    letra maior, preferindo linhas de largura parecida e o destaque inteiro numa linha; centra o bloco na zona."""
    x0, y0, x1, y1 = zona
    largura, altura = x1 - x0, y1 - y0
    palavras = texto.split()
    normal = " ".join(palavras)
    faixa = _achar(normal, destaque)
    extra = destaque if destaque and faixa is None else ""
    referencia, ref = _fonte(caminho_fonte, 200), 200
    melhor: tuple[float, float, list[str]] | None = None
    for linhas in _quebras(palavras, max_linhas - (1 if extra else 0)):
        todas = linhas + ([extra] if extra else [])
        larguras = [_largura(referencia, linha) for linha in todas]
        # altura aproximada do bloco, em "em": ~0,95 da 1ª linha (com acento) + 1 por linha a mais
        tamanho = min(tamanho_max, ref * largura / max(larguras), altura / (0.95 + len(todas) - 1))
        irregular = 1 - min(larguras) / max(larguras)
        nota = tamanho * (1 - 0.15 * irregular) * (1.0 if _destaque_inteiro(linhas, faixa) else 0.94)
        if melhor is None or nota > melhor[0]:
            melhor = (nota, tamanho, todas)
    if melhor is None:
        raise ValueError("texto da thumb vazio")
    _, tamanho_f, todas = melhor
    tamanho = max(int(tamanho_f), piso)
    while True:
        fonte = _fonte(caminho_fonte, tamanho)
        geo = _geometria(fonte, todas)
        if (geo["largura"] <= largura and geo["altura"] <= altura) or tamanho <= piso:
            break
        tamanho = max(piso, int(tamanho * 0.97))
    base0 = y0 + (altura - geo["altura"]) / 2 + geo["sobe"]
    linhas_pos = []
    inicio = 0
    for j, linha in enumerate(todas):
        if extra and j == len(todas) - 1:
            trecho: tuple[int, int] | None = (0, len(linha))
        else:
            fim = inicio + len(linha)
            trecho = None
            if faixa and faixa[0] < fim and faixa[1] > inicio:
                trecho = (max(faixa[0], inicio) - inicio, min(faixa[1], fim) - inicio)
            inicio = fim + 1
        linhas_pos.append({"texto": linha, "x": x0, "base": round(base0 + j * geo["passo"]), "destaque": trecho})
    return {"fonte": fonte, "tamanho": tamanho, "linhas": linhas_pos, "extra": bool(extra),
            "caixa": (x0, round(base0 - geo["sobe"]), x0 + int(geo["largura"]),
                      round(base0 - geo["sobe"] + geo["altura"]))}


def _layout_thumb(cfg: dict[str, Any], item: dict[str, Any]) -> dict[str, Any]:
    """Zonas da thumb: texto na esquerda (~55%), painel da imagem na direita, selo no canto do config e o canto
    inferior direito (18% × 12%) vazio para o carimbo de duração. Todo o conteúdo fica na mesma faixa: da margem de
    cima até um pouco acima desse canto, para as bordas de baixo alinharem."""
    w, h = THUMB
    margem = round(MARGEM_THUMB * w)
    proibido = (math.floor(w * (1 - CANTO_DURACAO[0])), math.floor(h * (1 - CANTO_DURACAO[1])), w, h)
    limite = proibido[1] - round(0.02 * h)
    painel = (round(0.575 * w), margem, w - margem, limite)
    selo = None
    if item["selo"]:
        fonte = _fonte(cfg["fontes"]["titulo"], round(0.05 * h))
        cap = _altura_maiuscula(fonte)
        espaco = 0.04 * fonte.size
        pad_v, pad_h = round(cap * 0.6), round(cap * 0.85)
        sw = round(_largura_espacada(fonte, item["selo"], espaco)) + 2 * pad_h
        sh = cap + 2 * pad_v
        recuo = round(0.024 * h)
        canto = cfg["selo_canto"]
        if canto == "superior-esquerdo":
            sx, sy = margem, margem
        elif canto == "superior-direito":  # dentro do painel, onde a imagem principal vai ficar
            sx, sy = painel[2] - recuo - sw, painel[1] + recuo
        else:
            sx, sy = margem, limite - sh
        selo = {"caixa": (sx, sy, sx + sw, sy + sh), "fonte": fonte, "espaco": espaco, "texto": item["selo"],
                "x": sx + pad_h, "base": sy + pad_v + cap}
    zona_y0, zona_y1 = margem, limite
    if selo and cfg["selo_canto"] == "superior-esquerdo":
        zona_y0 = selo["caixa"][3] + round(0.045 * h)
    elif selo and cfg["selo_canto"] == "inferior-esquerdo":
        zona_y1 = selo["caixa"][1] - round(0.045 * h)
    # piso de 8 px: o texto sempre cabe; se ficar pequeno, achados_thumbs avisa
    bloco = _bloco_texto(cfg["fontes"]["titulo"], item["texto"], item["destaque"],
                         (margem, zona_y0, round(0.55 * w), zona_y1), round(0.25 * h), 8)
    return {"painel": painel, "selo": selo, "texto": bloco, "tamanho": bloco["tamanho"], "proibido": proibido,
            "margem": margem}


def _pictograma(desenho: Desenho, cx: int, cy: int, lado: int, rgb: RGB) -> None:
    """Ícone de imagem (moldura, sol e montanhas) centrado em (cx, cy)."""
    traco = max(2, round(lado * 0.045))
    w, h = lado, round(lado * 0.76)
    x0, y0 = cx - w // 2, cy - h // 2
    desenho.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=round(lado * 0.09), outline=rgb, width=traco)
    r = round(lado * 0.085)
    sx, sy = x0 + round(w * 0.72), y0 + round(h * 0.3)
    desenho.ellipse((sx - r, sy - r, sx + r, sy + r), fill=rgb)
    pontos = [(x0 + w * 0.1, y0 + h * 0.84), (x0 + w * 0.36, y0 + h * 0.46), (x0 + w * 0.56, y0 + h * 0.7),
              (x0 + w * 0.7, y0 + h * 0.56), (x0 + w * 0.9, y0 + h * 0.84)]
    desenho.line([(round(x), round(y)) for x, y in pontos], fill=rgb, width=traco, joint="curve")


def desenhar_thumb(cfg: dict[str, Any], item: dict[str, Any]) -> Imagem:
    """Thumb-modelo 3840×2160: texto grande na esquerda (até 3 linhas, com o destaque na cor de destaque), painel
    da imagem principal na direita, selo no canto do config e o canto inferior direito vazio (carimbo de duração)."""
    Image, ImageDraw, _ = importar_pillow()
    c = _cores(cfg)
    lay = _layout_thumb(cfg, item)
    img = Image.new("RGB", THUMB, c["fundo"])
    d = ImageDraw.Draw(img)

    px0, py0, px1, py1 = lay["painel"]
    d.rounded_rectangle((px0, py0, px1 - 1, py1 - 1), radius=round(0.022 * THUMB[1]), fill=c["superficie"])
    traco = _misturar(c["superficie"], c["secundaria"], 0.45)
    cx, cy = (px0 + px1) // 2, (py0 + py1) // 2
    lado = round((px1 - px0) * 0.2)
    _pictograma(d, cx, cy - round(lado * 0.36), lado, traco)
    f_rotulo, espaco = _ajustar_espacado("[ IMAGEM PRINCIPAL ]", cfg["fontes"]["texto"], px1 - px0 - 120, 62, 20, 0.12)
    largura = _largura_espacada(f_rotulo, "[ IMAGEM PRINCIPAL ]", espaco)
    _texto_espacado(d, cx - largura / 2, cy + round(lado * 0.36) + _altura_maiuscula(f_rotulo) + 40,
                    "[ IMAGEM PRINCIPAL ]", f_rotulo, espaco, lambda _l: c["secundaria"])

    bloco = lay["texto"]
    fonte = bloco["fonte"]
    for linha in bloco["linhas"]:
        texto, trecho = linha["texto"], linha["destaque"]
        cortes = [0, *(trecho or ()), len(texto)]
        for a, b in zip(cortes, cortes[1:]):
            if a == b:
                continue
            em_destaque = trecho is not None and (a, b) == trecho
            d.text((linha["x"] + fonte.getlength(texto[:a]), linha["base"]), texto[a:b], font=fonte,
                   fill=c["destaque"] if em_destaque else c["texto"], anchor="ls")

    if lay["selo"]:
        selo = lay["selo"]
        sx0, sy0, sx1, sy1 = selo["caixa"]
        d.rounded_rectangle((sx0, sy0, sx1 - 1, sy1 - 1), radius=round((sy1 - sy0) * 0.22), fill=c["destaque"])
        tinta = _mais_legivel(c["destaque"], c["fundo"], c["texto"])
        _texto_espacado(d, selo["x"], selo["base"], selo["texto"], selo["fonte"], selo["espaco"], lambda _l: tinta)
    return img


# ------------------------------------------------------------------------------------------------------------ board

def licenca_fonte(caminho: str) -> str | None:
    """O texto de licença gravado na própria fonte (tabela name, nameID 13), ou None."""
    try:
        with open(caminho, "rb") as f:
            dados = f.read()
        base = struct.unpack(">I", dados[12:16])[0] if dados[:4] == b"ttcf" else 0
        (n_tabelas,) = struct.unpack(">H", dados[base + 4:base + 6])
        for i in range(n_tabelas):
            etiqueta, _, inicio, _ = struct.unpack(">4sIII", dados[base + 12 + 16 * i:base + 28 + 16 * i])
            if etiqueta != b"name":
                continue
            _, contagem, textos_em = struct.unpack(">HHH", dados[inicio:inicio + 6])
            achados = []
            for j in range(contagem):
                plataforma, _, _, nome_id, tamanho, desloc = struct.unpack(
                    ">HHHHHH", dados[inicio + 6 + 12 * j:inicio + 18 + 12 * j])
                if nome_id == 13:
                    bruto = dados[inicio + textos_em + desloc:inicio + textos_em + desloc + tamanho]
                    achados.append(bruto.decode("utf-16-be" if plataforma in (0, 3) else "latin-1",
                                                errors="replace"))
            return max(achados, key=len) if achados else None
    except (OSError, struct.error):
        return None
    return None


def rotulo_licenca(caminho: str) -> str:
    """'OFL' quando a fonte declara a SIL Open Font License; senão, um lembrete para conferir."""
    texto = licenca_fonte(caminho) or ""
    return "OFL" if "open font license" in texto.lower() or re.search(r"\bOFL\b", texto) else "licença: confira"


def _rotulo_secao(desenho: Desenho, x: int, base: int, texto: str, cfg: dict[str, Any], c: dict[str, RGB]) -> None:
    fonte = _fonte(cfg["fontes"]["texto"], 19)
    cap = _altura_maiuscula(fonte)
    desenho.rectangle((x, base - cap, x + 4, base - 1), fill=c["destaque"])
    _texto_espacado(desenho, x + 16, base, texto, fonte, 19 * 0.2, lambda _l: c["secundaria"])


def desenhar_board(cfg: dict[str, Any], *, avatar: Imagem | None = None) -> Imagem:
    """Prancha da marca 1920×1080: nome e slogan, as cores com nome, HEX e contraste, as fontes (com a licença), a
    foto do perfil a 98 e 48 px nos temas claro e escuro, e as regras da marca."""
    Image, ImageDraw, _ = importar_pillow()
    c = _cores(cfg)
    w, h = BOARD
    titulo, texto = cfg["fontes"]["titulo"], cfg["fontes"]["texto"]
    img = Image.new("RGB", BOARD, c["fundo"])
    d = ImageDraw.Draw(img)
    m = 84
    fio = _misturar(c["fundo"], c["texto"], 0.12)
    sec = c["secundaria"]
    f_legenda = _fonte(texto, 20)

    # cabeçalho: emblema; nome (uma ou duas linhas) e slogan centrados na altura dele, diminuindo até caber
    diametro, topo = 176, 64
    marca = _emblema(cfg, diametro, disco=True)
    img.paste(marca, (m, topo), marca)
    tx = m + diametro + 52
    largura_cab = w - m - tx
    nome: list[str] = []
    passos: list[float] = []
    bloco = 0.0
    f_nome = f_slogan = None
    for escala in (1.0, 0.85, 0.7, 0.55, 0.4):
        nome, f_nome = _uma_ou_duas(cfg["nome"], titulo, largura_cab, max(8, round(104 * escala)), 0.62)
        f_slogan = (ajustar_fonte(cfg["slogan"], texto, largura_cab, max(8, round(38 * escala)), 8)
                    if cfg["slogan"] else None)
        passos = [0.0] + [_passo_linhas(f_nome, a, b, 1.0) for a, b in zip(nome, nome[1:])]
        if f_slogan:
            passos.append(f_nome.getmetrics()[1] * 0.75 + _altura_maiuscula(f_nome) * 0.3
                          + _altura_maiuscula(f_slogan))
        bloco = _altura_maiuscula(f_nome) + sum(passos)
        if bloco <= diametro + 24:
            break
    assert f_nome is not None
    base = topo + diametro / 2 - bloco / 2 + _altura_maiuscula(f_nome)
    for i, linha in enumerate(nome):
        base += passos[i]
        d.text((tx, round(base)), linha, font=f_nome, fill=c["texto"], anchor="ls")
    if f_slogan:
        d.text((tx, round(base + passos[-1])), cfg["slogan"], font=f_slogan, fill=sec, anchor="ls")
    d.rectangle((m, 290, w - m, 291), fill=fio)

    # cores
    _rotulo_secao(d, m, 342, "CORES", cfg, c)
    vao_cor = 24
    largura_cor = (w - 2 * m - (len(NOMES_CORES) - 1) * vao_cor) // len(NOMES_CORES)
    y_cor, altura_cor = 366, 132
    f_cor = _fonte(texto, 24)
    for i, nome in enumerate(NOMES_CORES):
        x = m + i * (largura_cor + vao_cor)
        caixa = (x, y_cor, x + largura_cor, y_cor + altura_cor)
        _preencher(img, caixa, c[nome], raio=16)
        _contorno(img, caixa, fio, 2, raio=16)
        d.text((x, y_cor + altura_cor + 40), ROTULOS_CORES[nome], font=f_cor, fill=c["texto"], anchor="ls")
        legenda = cfg["cores"][nome]
        if nome in ("texto", "secundaria", "destaque"):
            legenda += f" · {num(contraste(c[nome], c['fundo']), 1)}:1 no fundo"
        d.text((x, y_cor + altura_cor + 72), legenda, font=f_legenda, fill=sec, anchor="ls")
    d.rectangle((m, 612, w - m, 613), fill=fio)

    # tipografia
    _rotulo_secao(d, m, 664, "TIPOGRAFIA", cfg, c)
    amostra = "Aa Bb Cc ÇÃÕÉÍ 0123"
    amostras = ((titulo, 66, 752, "títulos e thumbs"), (texto, 42, 860, "textos e rótulos"))
    for fonte_amostra, tamanho, base, uso in amostras:
        d.text((m, base), amostra, font=ajustar_fonte(amostra, fonte_amostra, 900, tamanho, 12), fill=c["texto"],
               anchor="ls")
        legenda = f"{os.path.basename(fonte_amostra)} · {rotulo_licenca(fonte_amostra)} · {uso}"
        d.text((m, base + 37), legenda, font=ajustar_fonte(legenda, texto, 900, 20, 10), fill=sec, anchor="ls")

    # foto do perfil a 98 e 48 px
    xr = 1060
    _rotulo_secao(d, xr, 664, "FOTO DO PERFIL · 98 E 48 PX", cfg, c)
    if avatar is None:
        avatar = desenhar_avatar(cfg)
    p98, p48 = _em_circulo(avatar, 98), _em_circulo(avatar, 48)
    vao_p = 24
    largura_p, altura_p, yp = (w - m - xr - vao_p) // 2, 216, 690
    f_p = _fonte(texto, 18)
    for k, (tema, fundo_p, tinta_p) in enumerate((("tema claro · #FFFFFF", TEMA_CLARO, (96, 96, 96)),
                                                 ("tema escuro · #0F0F0F", TEMA_ESCURO, (170, 170, 170)))):
        px = xr + k * (largura_p + vao_p)
        caixa = (px, yp, px + largura_p, yp + altura_p)
        _preencher(img, caixa, fundo_p, raio=14)
        _contorno(img, caixa, fio, 2, raio=14)
        d.text((px + 22, yp + 38), tema, font=f_p, fill=tinta_p, anchor="ls")
        x98, y98 = px + (largura_p - (98 + 64 + 48)) // 2, yp + 64
        x48, y48 = x98 + 98 + 64, y98 + (98 - 48) // 2
        img.paste(p98, (x98, y98), p98)
        img.paste(p48, (x48, y48), p48)
        for xc, lado in ((x98, 98), (x48, 48)):
            rotulo = f"{lado} px"
            d.text((xc + lado / 2 - f_p.getlength(rotulo) / 2, y98 + 98 + 34), rotulo, font=f_p, fill=tinta_p,
                   anchor="ls")

    # regras
    d.rectangle((m, 952, w - m, 953), fill=fio)
    _rotulo_secao(d, m, 1012, "REGRAS", cfg, c)
    f_regra = _fonte(texto, 26)
    x = m + 190
    for regra in REGRAS:
        _preencher(img, (x, 1012 - 14, x + 12, 1012 - 2), c["destaque"], raio=2)
        d.text((x + 26, 1012), regra, font=f_regra, fill=c["texto"], anchor="ls")
        x += 26 + round(f_regra.getlength(regra)) + 72
    return img


# ---------------------------------------------------------------------------------------------------------- gravação

def _gravar_png(img: Imagem, caminho: str) -> str:
    with escrever_atomico(caminho) as tmp:
        img.save(tmp, format="PNG", compress_level=9)
    return caminho


def _gravar_jpeg(img: Imagem, caminho: str) -> str:
    with escrever_atomico(caminho) as tmp:
        img.convert("RGB").save(tmp, format="JPEG", quality=90, subsampling=0, optimize=True)
    return caminho


def gerar(cfg: dict[str, Any], saida: str, ativos: list[str]) -> list[str]:
    """Desenha os ativos pedidos (nomes de ATIVOS; lista vazia = todos) e grava na pasta saida, criando-a se preciso.
    Devolve os caminhos gravados, na ordem de ATIVOS."""
    desconhecidos = [a for a in ativos if a not in ATIVOS]
    if desconhecidos:
        raise ValueError(f"ativo desconhecido: {', '.join(desconhecidos)} (use {', '.join(ATIVOS)})")
    pedidos = [a for a in ATIVOS if a in ativos] or list(ATIVOS)
    os.makedirs(saida, exist_ok=True)
    escritos: list[str] = []
    avatar = banner = None
    for ativo in pedidos:
        if ativo == "avatar":
            avatar = desenhar_avatar(cfg)
            escritos.append(_gravar_png(avatar, os.path.join(saida, ARQUIVOS["avatar"])))
        elif ativo in ("banner", "banner_guia"):
            if banner is None:
                banner = desenhar_banner(cfg, False)
            img = banner if ativo == "banner" else _aplicar_guia(banner.copy(), cfg)
            escritos.append(_gravar_png(img, os.path.join(saida, ARQUIVOS[ativo])))
        elif ativo == "marca_dagua":
            escritos.append(_gravar_png(desenhar_marca_dagua(cfg), os.path.join(saida, ARQUIVOS["marca_dagua"])))
        elif ativo == "thumbs":
            for item in cfg["thumbs"]:
                escritos.append(_gravar_jpeg(desenhar_thumb(cfg, item), os.path.join(saida, item["arquivo"])))
        elif ativo == "board":
            escritos.append(_gravar_png(desenhar_board(cfg, avatar=avatar), os.path.join(saida, ARQUIVOS["board"])))
    return escritos


# ------------------------------------------------------------------------------------------------------- conferência

def achados_contraste(cfg: dict[str, Any]) -> list[dict[str, str]]:
    """Contraste WCAG 2 de texto e destaque sobre o fundo: OK a partir de 4,5:1, AVISO abaixo."""
    c = _cores(cfg)
    achados = []
    for nome in ("texto", "destaque"):
        razao = contraste(c[nome], c["fundo"])
        nivel = "OK" if razao >= CONTRASTE_MIN else "AVISO"
        achados.append(achado(nivel, f"contraste {nome}/fundo",
                              f"{num(razao, 2)}:1 ({cfg['cores'][nome]} sobre {cfg['cores']['fundo']}; o mínimo "
                              f"para texto é {num(CONTRASTE_MIN, 1)}:1)"))
    return achados


def achados_thumbs(cfg: dict[str, Any]) -> list[dict[str, str]]:
    """Avisos do texto das thumbs: letra pequena demais para o celular, destaque que virou linha extra."""
    achados = []
    for item in cfg["thumbs"]:
        bloco = _layout_thumb(cfg, item)["texto"]
        campo = f"thumb: {item['arquivo']}"
        if bloco["tamanho"] < TEXTO_THUMB_PEQUENO * THUMB[1]:
            achados.append(achado("AVISO", campo, f"letra de {bloco['tamanho']} px numa thumb de {THUMB[1]}: o texto "
                                                  "está longo; encurte para ler no celular"))
        if bloco["extra"]:
            achados.append(achado("INFO", campo, f"o destaque {item['destaque']!r} não está no texto: saiu como "
                                                 "linha a mais"))
    return achados


def achados_banner(cfg: dict[str, Any]) -> list[dict[str, str]]:
    """Aviso se o nome no banner ficou pequeno (no celular, a área segura aparece com ~1/4 do tamanho)."""
    tamanho = _layout_banner(cfg)["tamanho_nome"]
    if tamanho >= NOME_BANNER_PEQUENO:
        return []
    return [achado("AVISO", f"banner: {ARQUIVOS['banner']}", f"o nome saiu com letra de {tamanho} px (no celular, "
                                                             f"~{tamanho // 4} px); um nome mais curto lê melhor")]


def _tipo_ativo(caminho: str, cfg: dict[str, Any]) -> str | None:
    nome = os.path.basename(caminho)
    tipos = {ARQUIVOS["avatar"]: "avatar", ARQUIVOS["banner"]: "banner", ARQUIVOS["marca_dagua"]: "marca_dagua"}
    if nome in tipos:
        return tipos[nome]
    return "thumb" if nome in {t["arquivo"] for t in cfg["thumbs"]} else None


def main(argv: list[str] | None = None) -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", required=True, help="JSON da marca (modelo: assets/exemplos/marca.json)")
    p.add_argument("--saida", required=True, help="pasta onde gravar os arquivos (criada se não existir)")
    p.add_argument("--json", help="grava também os achados da conferência neste arquivo JSON")
    p.add_argument("ativos", nargs="*", metavar="ATIVO", help=f"quais gerar: {', '.join(ATIVOS)} (padrão: todos)")
    a = p.parse_args(argv)
    errados = [x for x in a.ativos if x not in ATIVOS]
    if errados:
        p.error(f"ativo desconhecido: {', '.join(errados)}. Use: {', '.join(ATIVOS)}")
    try:
        cfg = ler_config(a.config)
    except ErroConfig as e:
        print(f"ERRO no config: {e}", file=sys.stderr)
        return 1
    importar_pillow()
    pedidos = a.ativos or list(ATIVOS)
    try:
        escritos = gerar(cfg, a.saida, pedidos)
    except OSError as e:
        print(f"ERRO ao gravar em {os.path.abspath(a.saida)}: {e}", file=sys.stderr)
        return 1

    linhas = []
    for caminho in escritos:
        info = ler_imagem(caminho)
        linhas.append([os.path.basename(caminho), f"{info['largura']}×{info['altura']}", info["formato"],
                       f"{num((info['bytes'] or 0) / 1000)} kB"])
    print(f"# Kit de marca: {cfg['nome']}\n\nPasta: {os.path.abspath(a.saida)}\n")
    print(tabela_md(["Arquivo", "Tamanho", "Formato", "Peso"], linhas))
    print()

    achados: list[dict[str, str]] = []
    for caminho in escritos:
        tipo = _tipo_ativo(caminho, cfg)
        if tipo:
            achados += conferir(caminho, tipo)
    achados += achados_contraste(cfg)
    if "banner" in pedidos or "banner_guia" in pedidos:
        achados += achados_banner(cfg)
    if "thumbs" in pedidos:
        achados += achados_thumbs(cfg)
    texto, codigo = relatorio_achados(achados, "Conferência do kit")
    print(texto)
    print("\nRevise a olho: banner-2560x1440-guia.png (área segura) e brand-board.png (leitura a 98 e 48 px). "
          "Envie ao YouTube o banner sem a guia.")
    if a.json:
        salvar_json(a.json, achados)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
