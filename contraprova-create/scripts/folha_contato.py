"""Monta folhas de contato: as thumbs dos concorrentes lado a lado, as thumbs do canal no tamanho do feed, ou a foto
do perfil a 98 e 48 px nos temas claro e escuro.

Uso:
  python -I folha_contato.py --modo concorrentes --imagens dados/referencia/raw/info --csv dados/referencia/videos.csv --saida folha-concorrentes.jpg --colunas 5 --max 30
  python -I folha_contato.py --modo legibilidade --imagens marca/assets --saida folha-legibilidade.png
  python -I folha_contato.py --modo avatar --imagens marca/assets/avatar-800.png --saida previa-avatar.png

Modos:
  concorrentes  células de 480×270 com a faixa "#posição · N views · id" e, se o CSV trouxer, o título embaixo.
                Com --csv (o videos.csv do catalogo_canal.py: colunas id, views, titulo), ordena por views, da maior
                para a menor. O yt-dlp grava a thumb como <id>.<ext>: o nome do arquivo liga a imagem à linha do CSV
  legibilidade  células de 246×138, o tamanho de uma thumb no feed, com o nome do arquivo embaixo. Se houver
                arquivos thumb*, só eles entram (foto, banner e marca d'água têm prévia própria)
  avatar        a imagem a 98 e a 48 px, recortada em círculo, sobre o tema claro (#FFFFFF) e o escuro (#0F0F0F)

--imagens aceita arquivos, pastas (sem subpastas) e padrões glob (*.jpg) e pula nomes com "guia" ou "brand-board".
Extensões: .jpg .jpeg .png .webp .gif .bmp. O formato da folha sai da extensão de --saida: .jpg/.jpeg (JPEG,
qualidade 85) ou .png. Saída: 0 ok, 1 nenhuma imagem utilizável (ou CSV ilegível), 2 uso errado.
"""
from __future__ import annotations

import argparse
import csv
import functools
import glob
import math
import os
import re
import sys
from typing import TYPE_CHECKING

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import PASTA_ASSETS, escrever_atomico, importar_pillow, num, preparar_saida  # noqa: E402

if TYPE_CHECKING:
    from PIL.Image import Image as Imagem
    from PIL.ImageFont import FreeTypeFont, ImageFont as FonteEmbutida

RGB = tuple[int, int, int]

EXTENSOES = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp")
IGNORAR = ("guia", "brand-board")
MODOS = ("concorrentes", "legibilidade", "avatar")
TAMANHOS = {"concorrentes": (480, 270), "legibilidade": (246, 138)}
COLUNAS_PADRAO = {"concorrentes": 5, "legibilidade": 4}
FONTE = os.path.join(PASTA_ASSETS, "fonts", "Montserrat-Bold.otf")
FUNDO = (15, 15, 15)               # #0F0F0F, o tema escuro do YouTube
CELULA_VAZIA = (38, 38, 38)        # onde a imagem não cobre a célula (ou não abriu)
COR_ROTULO = (241, 241, 241)
COR_ROTULO_2 = (170, 170, 170)
TEMA_CLARO = (255, 255, 255)
TEMA_ESCURO = (15, 15, 15)
MARGEM = 28                        # borda da folha
ESPACO = 16                        # entre células
TAMANHO_TITULO = 22
ALTURA_MAX = 60_000                # px; o JPEG não passa de 65.535
ID_ENTRE_COLCHETES = re.compile(r"\[([A-Za-z0-9_-]{11})\]")


# ----------------------------------------------------------------------------------------------------------- entrada

def listar_imagens(entradas: list[str]) -> list[str]:
    """Imagens das entradas (arquivos, pastas sem subpastas e padrões glob), sem repetir, em ordem de caminho.
    Fica só .jpg .jpeg .png .webp .gif .bmp e sai todo nome com "guia" ou "brand-board"."""
    achadas: dict[str, str] = {}
    for entrada in entradas:
        if os.path.isdir(entrada):
            candidatos = [os.path.join(entrada, nome) for nome in os.listdir(entrada)]
        elif os.path.isfile(entrada):
            candidatos = [entrada]
        else:
            candidatos = glob.glob(entrada)
        for caminho in candidatos:
            nome = os.path.basename(caminho).lower()
            if not nome.endswith(EXTENSOES) or any(x in nome for x in IGNORAR) or not os.path.isfile(caminho):
                continue
            achadas.setdefault(os.path.normcase(os.path.abspath(caminho)), caminho)
    return [achadas[chave] for chave in sorted(achadas)]


def _inteiro(texto: str) -> int:
    """Views do CSV como inteiro; vazio ou ilegível → -1 (desconhecido)."""
    t = (texto or "").strip().replace("_", "")
    if not t:
        return -1
    try:
        return int(t)
    except ValueError:
        try:
            valor = float(t)
        except ValueError:
            return -1
        return int(valor) if math.isfinite(valor) and valor >= 0 else -1


def _coluna(nome: str | None) -> str:
    return (nome or "").strip().lower().replace("í", "i")


def rotulos_do_csv(caminho: str) -> dict[str, tuple[int, str]]:
    """id do vídeo → (views, título), lidos do videos.csv do catalogo_canal.py (colunas id, views, titulo; UTF-8,
    com ou sem BOM). Views vazias ou ilegíveis viram -1. Coluna faltando → ValueError."""
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        leitor = csv.DictReader(f)
        faltam = [c for c in ("id", "views", "titulo") if c not in {_coluna(x) for x in leitor.fieldnames or []}]
        if faltam:
            raise ValueError(f"{caminho}: faltam as colunas {', '.join(faltam)} (o CSV precisa de id, views e titulo)")
        dados: dict[str, tuple[int, str]] = {}
        for bruta in leitor:
            linha = {_coluna(k): (v or "") for k, v in bruta.items() if k is not None and isinstance(v, str)}
            video = linha.get("id", "").strip()
            if video:
                dados[video] = (_inteiro(linha.get("views", "")), " ".join(linha.get("titulo", "").split()))
    return dados


def id_do_arquivo(caminho: str, ids: dict[str, tuple[int, str]] | set[str]) -> str:
    """O id do vídeo pelo nome do arquivo: <id>.<ext> (como o yt-dlp grava) ou '... [<id>].<ext>'."""
    nome = os.path.basename(caminho)
    raiz = os.path.splitext(nome)[0]
    if raiz in ids:
        return raiz
    m = ID_ENTRE_COLCHETES.search(nome)
    return m.group(1) if m and m.group(1) in ids else raiz


def itens_concorrentes(imagens: list[str], dados: dict[str, tuple[int, str]],
                       maximo: int) -> tuple[list[str], list[str]]:
    """Imagens e rótulos do modo concorrentes, até maximo. Com os dados do CSV, ordena por views (as sem views vão
    por último) e rotula '#posição · N views · id', com o título na 2ª linha; sem CSV, '#posição · nome'."""
    pares = [(caminho, id_do_arquivo(caminho, dados)) for caminho in imagens]
    if dados:
        pares.sort(key=lambda par: -dados.get(par[1], (-1, ""))[0])
    pares = pares[:maximo]
    rotulos = []
    for posicao, (_, video) in enumerate(pares, 1):
        if not dados:
            rotulos.append(f"#{posicao} · {video}")
            continue
        views, titulo = dados.get(video, (-1, ""))
        rotulo = f"#{posicao} · {num(views) if views >= 0 else '—'} views · {video}"
        rotulos.append(rotulo + (f"\n{titulo}" if titulo else ""))
    return [caminho for caminho, _ in pares], rotulos


# ----------------------------------------------------------------------------------------------------------- desenho

@functools.lru_cache(maxsize=32)
def _fonte(tamanho: int) -> FreeTypeFont | FonteEmbutida:
    """A Montserrat Bold da skill; se faltar, a fonte embutida do Pillow."""
    _, _, ImageFont = importar_pillow()
    try:
        return ImageFont.truetype(FONTE, tamanho)
    except OSError:
        return ImageFont.load_default(tamanho)


def _encurtar(texto: str, fonte: FreeTypeFont | FonteEmbutida, largura: int) -> str:
    """O texto cortado com reticências para caber em largura px."""
    if fonte.getlength(texto) <= largura:
        return texto
    baixo, alto = 0, len(texto)
    while alto - baixo > 1:
        meio = (baixo + alto) // 2
        if fonte.getlength(texto[:meio].rstrip() + "…") <= largura:
            baixo = meio
        else:
            alto = meio
    return texto[:baixo].rstrip() + "…"


def _tamanho_rotulo(largura_celula: int) -> int:
    return max(12, round(largura_celula / 26))


def altura_faixa(largura_celula: int, linhas: int) -> int:
    """Altura da faixa de rótulo embaixo de cada célula (0 sem rótulo)."""
    if linhas <= 0:
        return 0
    tamanho = _tamanho_rotulo(largura_celula)
    return round(tamanho * 0.6) + linhas * round(tamanho * 1.45)


def altura_titulo() -> int:
    return round(TAMANHO_TITULO * 2.4)


def dimensoes_folha(n: int, tamanho: tuple[int, int], colunas: int, linhas_rotulo: int,
                    com_titulo: bool) -> tuple[int, int]:
    """(largura, altura) da folha para n imagens. Com menos imagens que colunas, a folha encolhe."""
    w, h = tamanho
    cols = max(1, min(colunas, n))
    filas = max(1, math.ceil(n / cols))
    faixa = altura_faixa(w, linhas_rotulo)
    largura = 2 * MARGEM + cols * w + (cols - 1) * ESPACO
    altura = 2 * MARGEM + (altura_titulo() if com_titulo else 0) + filas * (h + faixa) + (filas - 1) * ESPACO
    return largura, altura


def _abrir(caminho: str, alvo: tuple[int, int] | None = None) -> Imagem | None:
    """A imagem (o 1º quadro, se animada) em RGBA, ou None se não abrir. alvo deixa o JPEG grande ser lido já
    reduzido (bem mais rápido)."""
    Image, _, _ = importar_pillow()
    try:
        with Image.open(caminho) as im:
            if alvo and im.format == "JPEG":
                im.draft("RGB", alvo)
            return im.convert("RGBA")
    except (OSError, ValueError, SyntaxError, EOFError, Image.DecompressionBombError):
        return None


def _sobre(img: Imagem, fundo: RGB) -> Imagem:
    """A imagem RGBA composta sobre uma cor (para a transparência não virar preto)."""
    Image, _, _ = importar_pillow()
    base = Image.new("RGBA", img.size, (*fundo, 255))
    base.alpha_composite(img)
    return base.convert("RGB")


def _celula(img: Imagem | None, tamanho: tuple[int, int], ajuste: str) -> Imagem:
    """A imagem no tamanho da célula. 'cobrir' corta as sobras no centro; 'conter' mostra a imagem inteira."""
    Image, ImageDraw, _ = importar_pillow()
    w, h = tamanho
    if img is None:
        celula = Image.new("RGB", tamanho, CELULA_VAZIA)
        ImageDraw.Draw(celula).text((w / 2, h / 2), "não abriu", font=_fonte(_tamanho_rotulo(w)), fill=COR_ROTULO_2,
                                    anchor="mm")
        return celula
    rgb = _sobre(img, CELULA_VAZIA)
    iw, ih = rgb.size
    if ajuste == "cobrir":
        proporcao = w / h
        if iw / ih > proporcao:
            corte = ih * proporcao
            caixa = ((iw - corte) / 2, 0.0, (iw + corte) / 2, float(ih))
        else:
            corte = iw / proporcao
            caixa = (0.0, (ih - corte) / 2, float(iw), (ih + corte) / 2)
        return rgb.resize(tamanho, Image.Resampling.LANCZOS, box=caixa, reducing_gap=3.0)
    escala = min(w / iw, h / ih)
    nw, nh = max(1, round(iw * escala)), max(1, round(ih * escala))
    celula = Image.new("RGB", tamanho, CELULA_VAZIA)
    celula.paste(rgb.resize((nw, nh), Image.Resampling.LANCZOS, reducing_gap=3.0), ((w - nw) // 2, (h - nh) // 2))
    return celula


def _mascara(tamanho: tuple[int, int], raio: float, forma: str = "retangulo") -> Imagem:
    """Máscara L de borda suave (desenhada 4× maior e reduzida)."""
    Image, ImageDraw, _ = importar_pillow()
    w, h = tamanho
    grande = Image.new("L", (w * 4, h * 4), 0)
    d = ImageDraw.Draw(grande)
    if forma == "elipse":
        d.ellipse((0, 0, w * 4 - 1, h * 4 - 1), fill=255)
    else:
        d.rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), radius=raio * 4, fill=255)
    return grande.resize(tamanho, Image.Resampling.LANCZOS)


def folha(imagens: list[str], rotulos: list[str], tamanho: tuple[int, int], colunas: int, *,
          titulo: str | None = None, ajuste: str = "conter", falhas: list[str] | None = None) -> Imagem:
    """Folha de contato: cada imagem numa célula de tamanho (largura, altura), com cantos arredondados como no feed,
    colunas por fila, e o rótulo embaixo (até duas linhas separadas por \\n; a 2ª sai mais apagada). ajuste:
    'conter' (a imagem inteira) ou 'cobrir' (corta as sobras, como as tarjas pretas das thumbs antigas). As que não
    abrirem viram uma célula "não abriu" e entram em falhas."""
    Image, ImageDraw, _ = importar_pillow()
    if not imagens:
        raise ValueError("nenhuma imagem para a folha")
    if len(rotulos) != len(imagens):
        raise ValueError("é preciso um rótulo por imagem")
    if colunas < 1:
        raise ValueError("colunas tem de ser 1 ou mais")
    w, h = tamanho
    linhas_rotulo = min(2, max((len(r.split("\n")) for r in rotulos if r), default=0))
    largura, altura = dimensoes_folha(len(imagens), tamanho, colunas, linhas_rotulo, bool(titulo))
    if altura > ALTURA_MAX:
        raise ValueError(f"a folha teria {num(altura)} px de altura: use --max menor ou mais --colunas")
    tela = Image.new("RGB", (largura, altura), FUNDO)
    d = ImageDraw.Draw(tela)
    topo = MARGEM
    if titulo:
        espaco_titulo = largura - 2 * MARGEM
        tamanho_t = TAMANHO_TITULO  # folha estreita: diminui a letra antes de cortar o título
        while tamanho_t > 14 and _fonte(tamanho_t).getlength(titulo) > espaco_titulo:
            tamanho_t -= 1
        f_titulo = _fonte(tamanho_t)
        d.text((MARGEM, MARGEM + TAMANHO_TITULO), _encurtar(titulo, f_titulo, espaco_titulo), font=f_titulo,
               fill=COR_ROTULO, anchor="ls")
        topo += altura_titulo()
    cols = max(1, min(colunas, len(imagens)))
    tamanho_r = _tamanho_rotulo(w)
    fonte = _fonte(tamanho_r)
    passo, folga = round(tamanho_r * 1.45), round(tamanho_r * 0.6)
    faixa = altura_faixa(w, linhas_rotulo)
    cantos = _mascara(tamanho, max(4, round(w * 0.03)))
    for i, (caminho, rotulo) in enumerate(zip(imagens, rotulos)):
        fila, coluna = divmod(i, cols)
        x = MARGEM + coluna * (w + ESPACO)
        y = topo + fila * (h + faixa + ESPACO)
        img = _abrir(caminho, (w * 2, h * 2))
        if img is None and falhas is not None:
            falhas.append(caminho)
        tela.paste(_celula(img, tamanho, ajuste), (x, y), cantos)
        for j, texto in enumerate(rotulo.split("\n")[:linhas_rotulo]):
            d.text((x, y + h + folga + tamanho_r + j * passo), _encurtar(texto, fonte, w), font=fonte,
                   fill=COR_ROTULO if j == 0 else COR_ROTULO_2, anchor="ls")
    return tela


def _em_circulo(img: Imagem, lado: int) -> Imagem:
    """A imagem reduzida a lado×lado (LANCZOS, como no navegador) e recortada em círculo suave, em RGBA."""
    Image, _, _ = importar_pillow()
    from PIL import ImageChops  # noqa: PLC0415  (o Pillow já foi confirmado acima)
    pequena = img.convert("RGBA").resize((lado, lado), Image.Resampling.LANCZOS, reducing_gap=3.0)
    pequena.putalpha(ImageChops.multiply(pequena.getchannel("A"), _mascara((lado, lado), 0, "elipse")))
    return pequena


def previa_avatar(caminho: str) -> Imagem:
    """A imagem a 98 e a 48 px, recortada em círculo, sobre o tema claro (#FFFFFF) e o escuro (#0F0F0F), com
    rótulos. Imagem que não é quadrada é cortada no centro, como o YouTube faz. Não abriu → ValueError."""
    Image, ImageDraw, _ = importar_pillow()
    img = _abrir(caminho)
    if img is None:
        raise ValueError(f"não abriu: {caminho}")
    lado = min(img.size)
    x0, y0 = (img.width - lado) // 2, (img.height - lado) // 2
    quadrada = img.crop((x0, y0, x0 + lado, y0 + lado))
    previas = {t: _em_circulo(quadrada, t) for t in (98, 48)}
    painel_l, painel_a, rodape = 400, 236, 44
    tela = Image.new("RGB", (2 * painel_l, painel_a + rodape), (28, 28, 28))
    d = ImageDraw.Draw(tela)
    fonte, fonte_peq = _fonte(17), _fonte(15)
    for k, (tema, fundo, tinta) in enumerate((("tema claro · #FFFFFF", TEMA_CLARO, (96, 96, 96)),
                                              ("tema escuro · #0F0F0F", TEMA_ESCURO, (170, 170, 170)))):
        px = k * painel_l
        d.rectangle((px, 0, px + painel_l - 1, painel_a - 1), fill=fundo)
        d.text((px + 22, 38), tema, font=fonte, fill=tinta, anchor="ls")
        x98, y98 = px + (painel_l - (98 + 72 + 48)) // 2, 72
        x48, y48 = x98 + 98 + 72, y98 + (98 - 48) // 2
        tela.paste(previas[98], (x98, y98), previas[98])
        tela.paste(previas[48], (x48, y48), previas[48])
        for xc, t in ((x98, 98), (x48, 48)):
            d.text((xc + t / 2, y98 + 98 + 36), f"{t} px", font=fonte, fill=tinta, anchor="ms")
    d.text((22, painel_a + rodape / 2), _encurtar(os.path.basename(caminho), fonte_peq, 2 * painel_l - 44),
           font=fonte_peq, fill=COR_ROTULO_2, anchor="lm")
    return tela


def _empilhar(imagens: list[Imagem]) -> Imagem:
    Image, _, _ = importar_pillow()
    vao = 12
    tela = Image.new("RGB", (max(i.width for i in imagens), sum(i.height for i in imagens) + vao * (len(imagens) - 1)),
                     FUNDO)
    y = 0
    for img in imagens:
        tela.paste(img, (0, y))
        y += img.height + vao
    return tela


# -------------------------------------------------------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--modo", required=True, choices=MODOS)
    p.add_argument("--imagens", required=True, nargs="+", metavar="CAMINHO",
                   help="arquivos, pastas (sem subpastas) ou padrões glob")
    p.add_argument("--csv", help="videos.csv do catalogo_canal.py (colunas id, views, titulo); só no modo concorrentes")
    p.add_argument("--saida", required=True, help="arquivo da folha: .jpg, .jpeg ou .png")
    p.add_argument("--colunas", type=int, help="células por fila (padrão: 5 em concorrentes, 4 em legibilidade)")
    p.add_argument("--max", type=int, default=60, help="no máximo N imagens (padrão: 60)")
    a = p.parse_args(argv)
    formato = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG"}.get(os.path.splitext(a.saida)[1].lower())
    if formato is None:
        p.error("--saida tem de terminar em .jpg, .jpeg ou .png")
    if a.colunas is not None and a.colunas < 1:
        p.error("--colunas tem de ser 1 ou mais")
    if a.max < 1:
        p.error("--max tem de ser 1 ou mais")
    if a.csv and a.modo != "concorrentes":
        p.error("--csv só vale no modo concorrentes")
    importar_pillow()

    saida_abs = os.path.normcase(os.path.abspath(a.saida))
    imagens = [c for c in listar_imagens(a.imagens) if os.path.normcase(os.path.abspath(c)) != saida_abs]
    if not imagens:
        print(f"ERRO: nenhuma imagem ({' '.join(EXTENSOES)}) em: {', '.join(a.imagens)}", file=sys.stderr)
        return 1
    falhas: list[str] = []
    try:
        if a.modo == "avatar":
            escolhidas = [c for c in imagens if "avatar" in os.path.basename(c).lower()] or imagens
            previas = []
            for caminho in escolhidas:
                try:
                    previas.append(previa_avatar(caminho))
                except ValueError:
                    falhas.append(caminho)
            if not previas:
                raise ValueError("nenhuma das imagens abriu")
            img = _empilhar(previas)
        elif a.modo == "concorrentes":
            dados = rotulos_do_csv(a.csv) if a.csv else {}
            escolhidas, rotulos = itens_concorrentes(imagens, dados, a.max)
            titulo = f"Concorrentes · {len(escolhidas)} thumbs" + (" · da mais vista para a menos vista" if dados
                                                                    else "")
            img = folha(escolhidas, rotulos, TAMANHOS["concorrentes"], a.colunas or COLUNAS_PADRAO["concorrentes"],
                        titulo=titulo, ajuste="cobrir", falhas=falhas)
        else:
            thumbs = [c for c in imagens if os.path.basename(c).lower().startswith("thumb")]
            escolhidas = (thumbs or imagens)[:a.max]
            img = folha(escolhidas, [os.path.basename(c) for c in escolhidas], TAMANHOS["legibilidade"],
                        a.colunas or COLUNAS_PADRAO["legibilidade"],
                        titulo=f"Legibilidade no feed (246×138) · {len(escolhidas)} thumb(s)",
                        ajuste="conter", falhas=falhas)
    except (OSError, ValueError) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 1
    if len(falhas) == len(escolhidas):
        print("ERRO: nenhuma das imagens abriu: " + ", ".join(falhas), file=sys.stderr)
        return 1
    try:
        with escrever_atomico(a.saida) as tmp:
            if formato == "JPEG":
                img.save(tmp, format="JPEG", quality=85, optimize=True)
            else:
                img.save(tmp, format="PNG")
    except OSError as e:
        print(f"ERRO ao gravar {os.path.abspath(a.saida)}: {e}", file=sys.stderr)
        return 1
    print(f"Folha gravada: {os.path.abspath(a.saida)} ({img.width}×{img.height}, "
          f"{len(escolhidas) - len(falhas)} imagem(ns), modo {a.modo})")
    for caminho in falhas:
        print(f"AVISO: não abriu: {caminho}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
