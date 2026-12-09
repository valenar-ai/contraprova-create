"""Funções comuns das ferramentas da skill contraprova-create.

Só biblioteca padrão. O yt-dlp (executável no PATH ou módulo yt_dlp) só é chamado pelas ferramentas que coletam do
YouTube, e o Pillow só pelas que desenham imagens. Nenhuma chave, nenhum login, nenhum cookie: tudo é dado público.
"""
from __future__ import annotations

import contextlib
import csv
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any, Iterable, Iterator, Sequence

VERSAO = "1.0.0"
UA = "Mozilla/5.0"
SP_ESTE_ANO = "EgIIBQ%3D%3D"  # filtro de busca do YouTube: data de envio "Este ano"
RAIZ_SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_ASSETS = os.path.join(RAIZ_SKILL, "assets")


# ---------------------------------------------------------------------------------------------------------------- saída

def preparar_saida() -> None:
    """Saída em UTF-8 quando ela vai para outro programa (pipe, arquivo, agente de IA).

    No Windows, a saída redirecionada usa a página de código local: acento vira "�" e caractere como "≥" derruba o
    print. O `python -I` ignora o PYTHONIOENCODING, então a correção fica aqui. No console interativo o Python já
    escreve Unicode; ali só se troca o erro de codificação por "?"."""
    for nome in ("stdout", "stderr"):
        fluxo = getattr(sys, nome, None)
        if fluxo is None or not hasattr(fluxo, "reconfigure"):
            continue
        try:
            if fluxo.isatty():
                fluxo.reconfigure(errors="replace")
            else:
                fluxo.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass


def tabela_md(cabecalho: list[str], linhas: list[list[Any]]) -> str:
    def celula(x: Any) -> str:
        return str(x).replace("|", "\\|").replace("\n", " ")

    saida = ["| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)]
    saida += ["| " + " | ".join(celula(c) for c in linha) + " |" for linha in linhas]
    return "\n".join(saida)


def achado(nivel: str, campo: str, mensagem: str) -> dict[str, str]:
    """Um item de conferência. nivel: ERRO (impede), AVISO (revise), INFO (para saber) ou OK."""
    return {"nivel": nivel, "campo": campo, "mensagem": mensagem}


def relatorio_achados(achados: list[dict[str, str]], titulo: str) -> tuple[str, int]:
    """Tabela dos achados, do mais grave ao mais leve, e o código de saída (1 se houver ERRO)."""
    ordem = {"ERRO": 0, "AVISO": 1, "INFO": 2, "OK": 3}
    linhas = [[a["nivel"], a["campo"], a["mensagem"]] for a in sorted(achados, key=lambda a: ordem.get(a["nivel"], 9))]
    erros = sum(a["nivel"] == "ERRO" for a in achados)
    avisos = sum(a["nivel"] == "AVISO" for a in achados)
    texto = "\n".join([f"# {titulo}", "", tabela_md(["Nível", "Campo", "Achado"], linhas), "",
                       f"{erros} erro(s), {avisos} aviso(s)."])
    return texto, (1 if erros else 0)


# ---------------------------------------------------------------------------------------------------------- números

def data_utc(texto: str | None) -> datetime:
    """'AAAA-MM-DD' vira meia-noite UTC daquele dia; None vira o instante atual (UTC)."""
    if not texto:
        return datetime.now(timezone.utc)
    return datetime.strptime(texto, "%Y-%m-%d").replace(tzinfo=timezone.utc)


def mediana(valores: Iterable[float]) -> float | None:
    v = list(valores)
    return statistics.median(v) if v else None


def fatia_top(valores: Sequence[float], n: int = 10) -> float:
    """Porcentagem da soma que está nos n maiores valores."""
    total = sum(valores)
    if total <= 0:
        return 0.0
    return 100.0 * sum(sorted(valores, reverse=True)[:n]) / total


def num(n: float | int | None, casas: int = 0) -> str:
    """Número no formato brasileiro (12.345 / 12,3). None vira '—'."""
    if n is None:
        return "—"
    texto = f"{n:,.{casas}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def carimbo() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def carimbo_local() -> str:
    """Data e hora locais com o deslocamento do fuso (ex.: 2026-12-08 14:35 UTC-03:00)."""
    agora = datetime.now().astimezone()
    deslocamento = agora.utcoffset()
    minutos = int(deslocamento.total_seconds() // 60) if deslocamento is not None else 0
    sinal = "+" if minutos >= 0 else "-"
    return f"{agora:%Y-%m-%d %H:%M} UTC{sinal}{abs(minutos) // 60:02d}:{abs(minutos) % 60:02d}"


# --------------------------------------------------------------------------------------------------------- arquivos

def ler_json(caminho: str) -> Any:
    with open(caminho, encoding="utf-8-sig") as f:
        return json.load(f)


@contextlib.contextmanager
def escrever_atomico(caminho: str) -> Iterator[str]:
    """Dá um caminho temporário na mesma pasta; no fim, força a gravação no disco e troca pelo nome final.

    Se algo falhar no meio, o arquivo antigo (se houver) fica intacto e o temporário é apagado: arquivo pela metade
    nunca fica com o nome final. Quem grava pelo Pillow tem de passar o formato (o temporário termina em .tmp)."""
    pasta = os.path.dirname(os.path.abspath(caminho))
    os.makedirs(pasta, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f".{os.path.basename(caminho)}.", suffix=".tmp", dir=pasta)
    os.close(fd)
    try:
        yield tmp
        with open(tmp, "rb+") as f:
            os.fsync(f.fileno())
        os.replace(tmp, caminho)
    except BaseException:
        with contextlib.suppress(OSError):
            os.remove(tmp)
        raise


def salvar_texto(caminho: str, texto: str) -> None:
    with escrever_atomico(caminho) as tmp:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)


def salvar_json(caminho: str, obj: Any) -> None:
    salvar_texto(caminho, json.dumps(obj, ensure_ascii=False, indent=1, default=str) + "\n")


def salvar_csv(caminho: str, linhas: list[dict[str, Any]]) -> None:
    """CSV em UTF-8 com BOM (abre com acento no Excel). Colunas na ordem em que aparecem."""
    campos: list[str] = []
    for linha in linhas:
        for k in linha:
            if k not in campos:
                campos.append(k)
    with escrever_atomico(caminho) as tmp:
        with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=campos)
            w.writeheader()
            w.writerows(linhas)


# -------------------------------------------------------------------------------------------------------------- rede

class _SemRedirecionar(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        return None


def _decodificar(bruto: bytes, charset: str | None) -> str:
    try:
        return bruto.decode("utf-8")
    except UnicodeDecodeError:
        return bruto.decode(charset or "latin-1", errors="replace")


def http_get(url: str, *, seguir: bool = True, timeout: int = 15,
             cabecalhos: dict[str, str] | None = None) -> tuple[int, str, dict[str, str]]:
    """GET simples. Devolve (status, corpo, cabeçalhos). Status 0 = sem resposta (timeout, DNS, conexão)."""
    abridor = urllib.request.build_opener() if seguir else urllib.request.build_opener(_SemRedirecionar)
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(cabecalhos or {})})
    try:
        with abridor.open(req, timeout=timeout) as r:
            bruto = r.read()
            return r.status, _decodificar(bruto, r.headers.get_content_charset()), dict(r.headers)
    except urllib.error.HTTPError as e:
        try:
            bruto = e.read()
        except Exception:  # corpo ilegível não muda o status
            bruto = b""
        return e.code, _decodificar(bruto, None), dict(e.headers or {})
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return 0, str(e), {}


# ----------------------------------------------------------------------------------------------------------- yt-dlp

_YT_DLP: list[str] | None = None
_YT_DLP_PROCURADO = False


def procurar_programa(nome: str) -> str | None:
    """Acha um programa só nas pastas absolutas do PATH, nunca na pasta atual.

    No Windows, shutil.which() também procura na pasta atual: um yt-dlp.bat em Downloads seria executado."""
    atual = os.path.normcase(os.path.abspath(os.getcwd()))
    extensoes = [e for e in os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(os.pathsep) if e] if os.name == "nt" else [""]
    for pasta in os.environ.get("PATH", "").split(os.pathsep):
        pasta = pasta.strip('"')
        if not pasta or not os.path.isabs(pasta) or os.path.normcase(os.path.abspath(pasta)) == atual:
            continue
        for ext in extensoes:
            candidato = os.path.join(pasta, nome + ext)
            if os.path.isfile(candidato) and (os.name == "nt" or os.access(candidato, os.X_OK)):
                return candidato
    return None


# `python -m` poria a pasta atual no sys.path; aqui ela é removida antes de importar o yt_dlp
_YT_DLP_MODULO = ("import sys; sys.path[:] = [p for p in sys.path if p]; import runpy; "
                  "runpy.run_module('yt_dlp', run_name='__main__', alter_sys=True)")


def comando_yt_dlp() -> list[str] | None:
    """Como chamar o yt-dlp aqui: o executável do PATH ou, se não houver, o módulo yt_dlp. None se não houver.

    O módulo é testado num processo sem `-I`, porque o modo isolado esconde a pasta de pacotes do usuário."""
    global _YT_DLP, _YT_DLP_PROCURADO
    if _YT_DLP_PROCURADO:
        return _YT_DLP
    _YT_DLP_PROCURADO = True
    exe = procurar_programa("yt-dlp")
    if exe:
        _YT_DLP = [exe]
        return _YT_DLP
    try:
        r = subprocess.run([sys.executable, "-c", _YT_DLP_MODULO, "--version"], capture_output=True, text=True, timeout=60)
        if r.returncode == 0 and r.stdout.strip():
            _YT_DLP = [sys.executable, "-c", _YT_DLP_MODULO]
    except (OSError, subprocess.TimeoutExpired):
        pass
    return _YT_DLP


SEM_YT_DLP = ("yt-dlp não encontrado. Instalar é baixar programa de terceiro: peça o OK do dono "
              "(references/ferramentas.md, 'Requisitos').")


def yt_dlp_json(args: list[str], timeout: int = 900) -> dict[str, Any]:
    """Roda `yt-dlp <args>` (os args devem incluir -J) e devolve o JSON. Falha vira RuntimeError com o fim do stderr."""
    cmd = comando_yt_dlp()
    if cmd is None:
        raise RuntimeError(SEM_YT_DLP)
    try:
        r = subprocess.run([*cmd, "--no-warnings", *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired as e:
        raise RuntimeError(f"yt-dlp passou de {timeout} s: {' '.join(args)[:200]}") from e
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError(f"yt-dlp saiu com {r.returncode}: {r.stderr.strip()[-400:]}")
    return json.loads(r.stdout)


def yt_dlp_arquivos(args: list[str], timeout: int) -> tuple[int, str]:
    """Roda o yt-dlp para gravar arquivos (info.json, legenda, thumb). Devolve (código, fim do stderr) sem levantar
    erro: quem chama conta os arquivos que chegaram."""
    cmd = comando_yt_dlp()
    if cmd is None:
        return 127, SEM_YT_DLP
    try:
        r = subprocess.run([*cmd, "--no-warnings", *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, f"passou de {timeout} s"
    return r.returncode, r.stderr.strip()[-1500:]


# ---------------------------------------------------------------------------------------------------------- YouTube

def url_canal(canal: str) -> str:
    """@handle, handle, UC… ou URL → URL base do canal, sem a aba."""
    c = canal.strip().rstrip("/")
    if c.startswith("http"):
        for aba in ("/videos", "/shorts", "/streams", "/playlists", "/featured", "/about", "/posts"):
            if c.endswith(aba):
                c = c[: -len(aba)]
        return c
    if c.startswith("UC") and len(c) == 24:
        return f"https://www.youtube.com/channel/{c}"
    return f"https://www.youtube.com/@{c.lstrip('@')}"


def titulo_original(video_id: str) -> str | None:
    """Título original do vídeo pelo oEmbed público. A busca e a listagem do yt-dlp devolvem títulos traduzidos
    automaticamente para o inglês, e um filtro de título no idioma original perde esses vídeos. None se o oEmbed não
    responder."""
    url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
    status, corpo, _ = http_get(url, timeout=15)
    if status != 200:
        return None
    try:
        return json.loads(corpo).get("title")
    except ValueError:
        return None


def inscritos_texto(texto: str) -> int | None:
    """'1.23K' → 1230; '4.50M' → 4500000; '450' → 450; '1,234' → 1234. Texto fora do formato → None."""
    m = re.fullmatch(r"([\d.,]+)\s*([KMB]?)", (texto or "").strip(), re.I)
    if not m:
        return None
    numero, sufixo = m.group(1), m.group(2).upper()
    if sufixo:
        numero = numero.replace(",", ".")
    else:
        numero = numero.replace(",", "").replace(".", "")
    try:
        valor = float(numero)
    except ValueError:
        return None
    return int(round(valor * {"": 1, "K": 1_000, "M": 1_000_000, "B": 1_000_000_000}[sufixo]))


def inscritos_do_sobre(html: str) -> tuple[bool, int | None]:
    """Inscritos do painel Sobre do próprio canal (aboutChannelViewModel → "subscriberCountText":"3.33M subscribers"),
    na página <canal>/about. Devolve (achou_o_painel, inscritos).

    Por que o painel Sobre: o 1º "X subscribers" solto no HTML costuma ser de um canal em destaque, e o cabeçalho da
    página principal muda de estrutura entre pedidos."""
    if '"aboutChannelViewModel"' not in html:
        return False, None
    # no painel Sobre o campo é uma string; nos cartões de outros canais é um objeto ({"simpleText": ...})
    m = re.search(r'"subscriberCountText":"([\d.,]+[KMB]?) subscribers?"', html)
    return True, (inscritos_texto(m.group(1)) if m else None)


def inscritos_da_pagina(canal: str) -> int | None:
    """Inscritos lidos do painel Sobre da página pública, para quando o yt-dlp não traz o channel_follower_count.
    Canal que esconde os inscritos, ou página que não abre, → None."""
    for espera in (0, 3, 8):  # a página às vezes vem sem o painel (429 ou variante)
        if espera:
            time.sleep(espera)
        status, html, _ = http_get(url_canal(canal) + "/about", cabecalhos={"Accept-Language": "en-US,en;q=0.9"},
                                   timeout=25)
        if status != 200:
            continue
        achou, n = inscritos_do_sobre(html)
        if achou:
            return n  # painel sem número = inscritos escondidos pelo dono
    return None


def ler_sobre(html: str) -> dict[str, str | None]:
    """País e data de entrada do HTML da aba Sobre (pedida em inglês). None no que não achar."""
    pais = re.search(r'"country":"([^"]{2,60})"', html)
    entrou = re.search(r'"joinedDateText":\{"content":"(?:Joined )?([^"]{5,40})"', html)
    return {"pais": pais.group(1) if pais else None, "entrou": entrou.group(1) if entrou else None, "erro": None}


def sobre(canal: str) -> dict[str, str | None]:
    """País e data de entrada da aba Sobre pública. Melhor esforço."""
    status, html, _ = http_get(f"{url_canal(canal)}/about", cabecalhos={"Accept-Language": "en-US,en;q=0.9"},
                               timeout=25)
    if status != 200:
        return {"pais": None, "entrou": None, "erro": f"HTTP {status}"}
    return ler_sobre(html)


# ----------------------------------------------------------------------------------------------------------- Pillow

def importar_pillow() -> tuple[Any, Any, Any]:
    """(Image, ImageDraw, ImageFont) do Pillow, ou sai com a instrução de instalação."""
    try:
        from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415
    except ImportError:
        raise SystemExit("Pillow não está instalado, e esta ferramenta precisa dele. Instalar é baixar programa de "
                         "terceiro: com o OK do dono, rode  python -m pip install pillow") from None
    return Image, ImageDraw, ImageFont
