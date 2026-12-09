"""Reabre as fontes do roteiro e confere se a frase que sustenta cada número está lá.

Uso:
  python -I conferir_fontes.py episodios/ep01
  python -I conferir_fontes.py episodios/ep01 --tsv outro.tsv --saida resultado.txt
  python -I conferir_fontes.py episodios/ep01 --sem-cache        (baixa tudo de novo e não guarda cópia)

Lê <pasta>/checagem.tsv: três colunas separadas por TAB (id, url, trecho). Linha vazia, linha começada por # e o
cabeçalho id<TAB>url<TAB>trecho são pulados. Para cada linha:
- baixa a fonte (http://, https:// ou file://): PDF vira texto pelo PyMuPDF; HTML perde script, estilo e marcação;
- normaliza os dois lados (aspas, travessões, espaços, ligaduras, hifenização de fim de linha, caracteres invisíveis,
  maiúsculas);
- procura o trecho literal e escreve OK, com o contexto em volta, ou FALTA.
Grava o resultado em <pasta>/checagem-resultado.txt, com data e hora. Sai com 1 se faltar trecho, se uma fonte não
abrir, se houver linha inválida ou se não houver trecho nenhum. --tsv e --saida são caminhos a partir da pasta atual.

Cópia das fontes da internet em <pasta>/_cache_fontes/ (pelo hash da URL), para repetir sem baixar de novo; arquivo
local (file://) é lido na hora. Não usa cookie nem login: site que bloqueia robô entra pela cópia aberta (PMC,
repositório da instituição).

Dicas:
- FALTA numa frase que ESTÁ na fonte: comece o trecho depois de símbolos especiais (∼, ≈, sobrescritos); o PDF pode
  trocá-los por um caractere invisível ou por outro símbolo.
- Resultado de modelo (projeção, cenário): leia o parágrafo inteiro e escreva o cenário junto com o número.
- Fonte que mudou, ou que veio bloqueada na primeira vez: rode de novo com --sem-cache.
"""
from __future__ import annotations

import argparse
import codecs
import hashlib
import html
import importlib
import os
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import carimbo_local, escrever_atomico, num, preparar_saida, salvar_texto  # noqa: E402

# User-Agent de navegador comum: há site que recusa o do Python e o "Mozilla/5.0" curto.
UA_NAVEGADOR = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0 Safari/537.36")
LIMITE_BYTES = 100 * 1_048_576
CONTEXTO = 60        # caracteres de cada lado do trecho encontrado
POUCO_TEXTO = 200    # fonte com menos texto que isso provavelmente não veio inteira
SEM_PYMUPDF = "PDF: instale o PyMuPDF com o OK do dono (python -m pip install pymupdf)"
CABECALHO = "id\turl\ttrecho"


# ------------------------------------------------------------------------------------------------- normalização

_TROCAS = str.maketrans({
    "\u2018": "'", "\u2019": "'",                     # aspas simples curvas
    "\u201c": '"', "\u201d": '"',                     # aspas duplas curvas
    "\u2010": "-", "\u2011": "-", "\u2012": "-",      # hífen, hífen inseparável, traço de algarismo
    "\u2013": "-", "\u2014": "-", "\u2212": "-",      # meia-risca, travessão, sinal de menos
    "\u00a0": " ", "\u2007": " ", "\u202f": " ",      # espaços que não quebram
    "\u2248": "~", "\u223c": "~",                     # quase igual, til matemático
    "\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl",  # ligaduras de PDF
    "\u200b": "", "\u200c": "", "\u200d": "", "\u2060": "", "\ufeff": "",            # invisíveis de largura zero
})
# Controles C0 (menos \t e \n; \v e \f, quebra de página de PDF, viram espaço adiante), DEL e controles C1.
_CONTROLES = re.compile(r"[\x00-\x08\x0e-\x1f\x7f-\x9f]")


def normalizar(texto: str) -> str:
    """Texto pronto para comparar: entidades HTML resolvidas; hífen suave e hifenização de fim de linha desfeitos;
    controles invisíveis fora; forma Unicode NFKC (acento composto igual ao decomposto); aspas, travessões, espaços
    especiais e ligaduras trocados pelos simples; espaços seguidos viram um só; tudo em minúsculas.

    Os controles saem porque um PDF já trocou o til matemático (U+223C) por um \\x01 invisível e a checagem falhou."""
    t = html.unescape(texto).replace("\r\n", "\n").replace("\r", "\n")
    t = re.sub(r"\u00ad[ \t]*\n\s*", "", t).replace("\u00ad", "")  # hífen suave, inclusive na quebra de linha
    t = re.sub(r"[-\u2010][ \t]*\n\s*", "", t)                     # hifenização de fim de linha
    t = _CONTROLES.sub("", t)
    t = unicodedata.normalize("NFKC", t).translate(_TROCAS)
    return re.sub(r"\s+", " ", t).strip().lower()


def _posicao(alvo: str, agulha: str) -> int:
    return alvo.find(agulha) if agulha else -1


def procurar(texto: str, trecho: str) -> int:
    """Posição do trecho no texto, os dois normalizados (a posição vale no texto normalizado); -1 se não estiver.
    Trecho que fica vazio depois de normalizado nunca é encontrado."""
    return _posicao(normalizar(texto), normalizar(trecho))


# ------------------------------------------------------------------------------------------------------- download

def _abrir(url: str) -> bytes:
    """Bytes de um endereço http(s) ou file://, até LIMITE_BYTES. Erro HTTP (403, 404) sobe como exceção."""
    esquema = urllib.parse.urlsplit(url).scheme.lower()
    if esquema not in ("http", "https", "file"):
        raise ValueError("o endereço tem de começar com http://, https:// ou file://")
    pedido = urllib.request.Request(url, headers={"User-Agent": UA_NAVEGADOR, "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(pedido, timeout=60) as resposta:  # esquema conferido acima
        bruto: bytes = resposta.read(LIMITE_BYTES + 1)
    if len(bruto) > LIMITE_BYTES:
        raise RuntimeError(f"a fonte passa de {num(LIMITE_BYTES // 1_048_576)} MB")
    return bruto


def _guardar(destino: str, bruto: bytes) -> None:
    """Grava a cópia no cache sem deixar arquivo pela metade (escrever_atomico, o mesmo do salvar_texto: os bytes de
    um PDF não passam por um gravador de texto)."""
    try:
        with escrever_atomico(destino) as tmp:
            with open(tmp, "wb") as f:
                f.write(bruto)
    except OSError as e:  # sem a cópia a checagem segue; só baixa de novo na próxima vez
        print(f"aviso: não guardei a cópia em {destino} ({e.strerror or e})", file=sys.stderr)


def _pymupdf() -> Any:
    """O módulo do PyMuPDF (nome novo pymupdf ou antigo fitz), importado só quando aparece um PDF."""
    for nome in ("pymupdf", "fitz"):
        try:
            return importlib.import_module(nome)
        except ImportError:
            continue
    raise RuntimeError(SEM_PYMUPDF)


def _texto_pdf(bruto: bytes) -> str:
    fitz = _pymupdf()
    with fitz.open(stream=bruto, filetype="pdf") as doc:
        if doc.needs_pass:
            raise RuntimeError("PDF protegido por senha")
        return "\n".join(pagina.get_text() for pagina in doc)


_META_CHARSET = re.compile(rb"""<meta[^>]+charset\s*=\s*["']?\s*([A-Za-z0-9._:-]+)""", re.I)
_EM_LINHA = ("a", "abbr", "b", "bdi", "bdo", "cite", "code", "data", "del", "dfn", "em", "font", "i", "ins", "kbd",
             "mark", "q", "s", "samp", "small", "span", "strong", "sub", "sup", "time", "u", "var", "wbr")
_TAG_EM_LINHA = re.compile(rf"</?(?:{'|'.join(_EM_LINHA)})\b[^>]*>", re.I)


def _decodificar_html(bruto: bytes) -> str:
    """UTF-8 quando for; senão o charset declarado na página (ISO-8859-1 lido como Windows-1252, como os navegadores
    fazem); senão Windows-1252. Site antigo em português ainda usa ISO-8859-1, e "ção" virava lixo."""
    try:
        return bruto.decode("utf-8")
    except UnicodeDecodeError:
        pass
    candidatos: list[str] = []
    m = _META_CHARSET.search(bruto[:8192])
    if m:
        try:
            nome = codecs.lookup(m.group(1).decode("ascii")).name
            candidatos.append("cp1252" if nome in ("latin-1", "iso8859-1", "ascii") else nome)
        except LookupError:
            pass
    candidatos.append("cp1252")
    for nome in candidatos:
        try:
            return bruto.decode(nome)
        except (UnicodeError, LookupError):  # LookupError: charset que não é de texto (base64, zlib)
            continue
    return bruto.decode("latin-1")  # nunca falha


def _texto_html(bruto: bytes) -> str:
    """Texto visível do HTML: sem script, estilo e comentários. Tag de texto corrido (b, i, a, span, sup...) some sem
    deixar espaço, como no navegador ("<b>OMS</b>," fica "OMS,"); as outras viram espaço."""
    texto = _decodificar_html(bruto)
    texto = re.sub(r"(?is)<(script|style)\b[^>]*>.*?</\1\s*>", " ", texto)
    texto = re.sub(r"(?s)<!--.*?-->", " ", texto)
    texto = _TAG_EM_LINHA.sub("", texto)
    texto = re.sub(r"<[^>]+>", " ", texto)
    return html.unescape(texto)


def baixar(url: str, cache: str | None) -> tuple[str, str]:
    """(tipo, texto) da fonte: "pdf" quando os bytes começam com %PDF-, senão "html". Com cache (uma pasta), guarda
    os bytes de http(s) em <cache>/<sha1(url)[:16]> e os reaproveita; arquivo local é sempre lido na hora."""
    destino: str | None = None
    if cache and urllib.parse.urlsplit(url).scheme.lower() in ("http", "https"):
        destino = os.path.join(cache, hashlib.sha1(url.encode("utf-8"), usedforsecurity=False).hexdigest()[:16])
    if destino and os.path.isfile(destino):
        with open(destino, "rb") as f:
            bruto = f.read()
    else:
        bruto = _abrir(url)
        if destino:
            _guardar(destino, bruto)
    if bruto[:1024].lstrip().startswith(b"%PDF-"):
        return "pdf", _texto_pdf(bruto)
    return "html", _texto_html(bruto)


# ------------------------------------------------------------------------------------------------------ checagem

def ler_linhas(caminho: str) -> list[str]:
    """Linhas de dados do TSV: sem as vazias, sem os comentários (#) e sem o cabeçalho id/url/trecho."""
    with open(caminho, encoding="utf-8-sig") as f:
        brutas = f.read().split("\n")
    linhas: list[str] = []
    for linha in brutas:
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        if "\t".join(p.strip() for p in linha.split("\t")).lower() == CABECALHO:
            continue
        linhas.append(linha)
    return linhas


def conferir_linha(linha: str, cache: str | None,
                   memoria: dict[str, tuple[str, str] | Exception] | None = None) -> tuple[bool, str]:
    """Confere uma linha do TSV. Devolve (achou, resultado no formato do relatório).

    memoria (opcional) guarda o que já foi lido nesta rodada, url → (tipo, texto normalizado) ou o erro, para não
    baixar nem converter de novo a mesma fonte quando vários trechos vêm dela."""
    partes = [p.strip() for p in linha.rstrip().split("\t")]
    if len(partes) != 3 or not all(partes) or not normalizar(partes[2]):
        motivo = f"achei {num(len(partes))} coluna(s)" if len(partes) != 3 else "uma das colunas está vazia"
        return False, f"LINHA INVÁLIDA: {linha.rstrip()}\n      esperado: id<TAB>url<TAB>trecho ({motivo})"
    fid, url, trecho = partes
    lido = memoria.get(url) if memoria is not None else None
    if lido is None:
        try:
            tipo, texto = baixar(url, cache)
            lido = (tipo, normalizar(texto))
        except Exception as e:  # rede, 403, 404, PDF ilegível, falta do PyMuPDF: vira ERRO com o motivo
            lido = e
        if memoria is not None:
            memoria[url] = lido
    if isinstance(lido, Exception):
        return False, f"ERRO  {fid}  {url}\n      {type(lido).__name__}: {lido}"
    tipo, alvo = lido
    agulha = normalizar(trecho)
    pos = _posicao(alvo, agulha)
    if pos >= 0:
        contexto = alvo[max(0, pos - CONTEXTO): pos + len(agulha) + CONTEXTO]
        return True, f"OK    {fid}  ({tipo})  ...{contexto}..."
    resultado = f"FALTA {fid}  ({tipo})  {url}\n      trecho: {trecho}"
    if len(alvo) < POUCO_TEXTO:
        resultado += (f"\n      a fonte veio com só {num(len(alvo))} caracteres de texto (PDF de imagem, página "
                      "montada por JavaScript ou bloqueio de robô?)")
    return False, resultado


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pasta", help="pasta do episódio, onde ficam o checagem.tsv, o resultado e o cache")
    p.add_argument("--tsv", help="outro arquivo de checagem (padrão: <pasta>/checagem.tsv)")
    p.add_argument("--saida", help="onde gravar o resultado (padrão: <pasta>/checagem-resultado.txt)")
    p.add_argument("--sem-cache", action="store_true", help="baixa tudo de novo e não guarda cópia")
    a = p.parse_args()
    if not os.path.isdir(a.pasta):
        p.error(f"pasta não encontrada: {a.pasta}")
    tsv = a.tsv or os.path.join(a.pasta, "checagem.tsv")
    try:
        linhas = ler_linhas(tsv)
    except OSError as e:
        p.error(f"não abri {tsv} ({e.strerror or e})")
    except UnicodeDecodeError:
        p.error(f"{tsv} não está em UTF-8; salve de novo como UTF-8")
    cache = None if a.sem_cache else os.path.join(a.pasta, "_cache_fontes")
    memoria: dict[str, tuple[str, str] | Exception] = {}

    saida: list[str] = []

    def escrever(texto: str) -> None:  # imprime na hora (a checagem pode demorar) e guarda para o arquivo
        saida.append(texto)
        print(texto, flush=True)

    escrever(f"Checagem de fontes, {carimbo_local()}")
    encontrados = 0
    for linha in linhas:
        achou, resultado = conferir_linha(linha, cache, memoria)
        encontrados += achou
        escrever(resultado)
    if not linhas:
        escrever(f"Nenhum trecho para conferir em {tsv}.")
    escrever(f"\n{num(encontrados)} de {num(len(linhas))} trechos encontrados.")
    destino = a.saida or os.path.join(a.pasta, "checagem-resultado.txt")
    try:
        salvar_texto(destino, "\n".join(saida) + "\n")
    except OSError as e:
        print(f"não gravei o resultado em {destino} ({e.strerror or e})", file=sys.stderr)
        return 1
    return 0 if linhas and encontrados == len(linhas) else 1


if __name__ == "__main__":
    sys.exit(main())
