"""Confirma IDs e links de vídeo do YouTube pelo oEmbed público: o vídeo existe? é do canal certo?

Uso:
  python -I conferir_videos.py dQw4w9WgXcQ https://youtu.be/XXXXXXXXXXX https://www.youtube.com/shorts/XXXXXXXXXXX
  python -I conferir_videos.py --lista ids.txt --canal NomeDoCanal --json saida.json

Por quê: um ID de vídeo digitado à mão já mandou o público para o lugar errado. Copie sempre o ID do YouTube Studio e
confirme aqui antes de pôr o link em descrição, tela final, card ou comentário fixado.

O oEmbed responde 200 para vídeo público e para não listado (não distingue os dois); vídeo privado, removido ou ID
errado não passa. Aceita o ID puro (11 caracteres) e os links watch?v=, youtu.be/, /shorts/, /embed/ e /live/.
--lista: um ID ou link por linha; linha vazia ou começada por # é ignorada.
--canal: o canal esperado (o handle sem arroba, o link do canal ou o ID UC…); vídeo de outro canal é ERRO.
Sem chave e sem login: só a resposta pública do YouTube. Sai com 1 se houver ERRO.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import achado, carimbo, http_get, preparar_saida, relatorio_achados, salvar_json, tabela_md  # noqa: E402

OEMBED = "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={id}&format=json"
ESPERA_NOVA_TENTATIVA = 2.0  # segundos antes de repetir um pedido sem resposta, com 429 ou com erro do servidor
LEITURAS = {
    200: "existe (público ou não listado)",
    404: "não encontrado pelo oEmbed (ID errado, privado ou removido)",
    400: "não encontrado pelo oEmbed (ID inexistente ou malformado)",
    0: "sem resposta",
}
_ID = re.compile(r"[A-Za-z0-9_-]{11}")
_UC = re.compile(r"UC[A-Za-z0-9_-]{22}")
_HOSTS_YOUTUBE = frozenset({"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com",
                            "youtube-nocookie.com", "www.youtube-nocookie.com"})
_HOSTS_CURTOS = frozenset({"youtu.be", "www.youtu.be"})
_PREFIXOS = frozenset({"shorts", "embed", "live", "v"})


# ------------------------------------------------------------------------------------------------------ entradas

def _partes_url(texto: str) -> tuple[str, list[str], str] | None:
    """(host, segmentos do caminho, query) de um link, com ou sem https://; None se não for um link legível."""
    t = texto if "://" in texto else "https://" + texto
    try:
        partes = urllib.parse.urlsplit(t)
        host = (partes.hostname or "").lower()
    except ValueError:  # colchete de IPv6 malformado, porta inválida
        return None
    return host, [s for s in partes.path.split("/") if s], partes.query


def extrair_id(texto: str) -> str | None:
    """ID de 11 caracteres de um ID puro ou de um link do YouTube (watch?v= em qualquer ordem da query, nos hosts
    www., m. e music.; youtu.be/; /shorts/; /embed/; /live/). None se não achar."""
    t = texto.strip().strip("<>\"'")
    if _ID.fullmatch(t):
        return t
    partes = _partes_url(t)
    if partes is None:
        return None
    host, segmentos, query = partes
    candidato: str | None = None
    if host in _HOSTS_CURTOS and segmentos:
        candidato = segmentos[0]
    elif host in _HOSTS_YOUTUBE and segmentos:
        if segmentos[0] == "watch":
            candidato = (urllib.parse.parse_qs(query).get("v") or [None])[0]
        elif segmentos[0] in _PREFIXOS and len(segmentos) > 1:
            candidato = segmentos[1]
    return candidato if candidato and _ID.fullmatch(candidato) else None


def ler_lista(caminho: str) -> list[str]:
    """Uma entrada por linha; linha vazia ou começada por # fica de fora."""
    with open(caminho, encoding="utf-8-sig") as f:
        return [linha.strip() for linha in f if linha.strip() and not linha.strip().startswith("#")]


# ---------------------------------------------------------------------------------------------------------- rede

def consultar(video_id: str) -> tuple[int, dict[str, Any]]:
    """(status HTTP, JSON do oEmbed) do vídeo; o JSON vem vazio quando o status não é 200. Status 0 = sem resposta.
    Sem resposta, 429 ou erro do servidor: tenta mais uma vez, depois de uma pausa curta."""
    url = OEMBED.format(id=urllib.parse.quote(video_id, safe=""))
    status, corpo = 0, ""
    for tentativa in range(2):
        if tentativa:
            time.sleep(ESPERA_NOVA_TENTATIVA)
        status, corpo, _cabecalhos = http_get(url, timeout=15)
        if status not in (0, 429) and status < 500:
            break
    if status != 200:
        return status, {}
    try:
        dados = json.loads(corpo)
    except ValueError:
        return status, {}
    return status, dados if isinstance(dados, dict) else {}


def leitura(status: int) -> str:
    """O que o status do oEmbed quer dizer."""
    return LEITURAS.get(status, f"não confirmado (HTTP {status})")


# ---------------------------------------------------------------------------------------------------------- canal

def _identidade(texto: str) -> tuple[str, str] | None:
    """('handle', nome em minúsculas) ou ('id', UC…) de um canal escrito como nome, nome com arroba, ID UC… ou link
    do canal. None quando não dá para saber (nome com espaço, link /c/ ou /user/, link que não é do YouTube)."""
    t = texto.strip()
    if not t:
        return None
    if _UC.fullmatch(t):
        return "id", t
    if "/" in t or "youtube." in t.lower():
        partes = _partes_url(t)
        if partes is None or partes[0] not in _HOSTS_YOUTUBE or not partes[1]:
            return None
        segmentos = [urllib.parse.unquote(s) for s in partes[1]]
        if segmentos[0].startswith("@") and len(segmentos[0]) > 1:
            return "handle", unicodedata.normalize("NFC", segmentos[0][1:]).casefold()
        if segmentos[0] == "channel" and len(segmentos) > 1 and _UC.fullmatch(segmentos[1]):
            return "id", segmentos[1]
        return None
    nome = t[1:] if t.startswith("@") else t
    if not nome or any(c.isspace() for c in nome):
        return None
    return "handle", unicodedata.normalize("NFC", nome).casefold()


def mesmo_canal(author_url: str, canal: str) -> bool | None:
    """O vídeo (author_url do oEmbed) é do canal esperado? canal pode ser o handle, com ou sem arroba, o link do canal
    ou o ID UC… de 24 caracteres. Compara handle com handle (sem diferença de caixa) e ID com ID; None quando não dá
    para decidir (um lado com handle e o outro com ID, link antigo, endereço vazio)."""
    autor, alvo = _identidade(author_url or ""), _identidade(canal or "")
    if autor is None or alvo is None or autor[0] != alvo[0]:
        return None
    return autor[1] == alvo[1]


# ---------------------------------------------------------------------------------------------------------- main

def _curto(texto: str, limite: int = 60) -> str:
    return texto if len(texto) <= limite else texto[: limite - 1] + "\u2026"


def conferir_entradas(entradas: list[str], canal: str | None = None
                      ) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    """Linhas da tabela e achados. Cada ID é consultado uma vez só, mesmo que apareça repetido."""
    respostas: dict[str, tuple[int, dict[str, Any]]] = {}
    linhas: list[dict[str, Any]] = []
    achados: list[dict[str, str]] = []
    for entrada in entradas:
        vid = extrair_id(entrada)
        linha: dict[str, Any] = {"entrada": entrada, "id": vid, "http": None, "leitura": None, "titulo": None,
                                 "canal": None, "author_url": None, "mesmo_canal": None}
        linhas.append(linha)
        if vid is None:
            linha["leitura"] = "não achei um ID de vídeo"
            achados.append(achado("ERRO", _curto(entrada), "não achei um ID de vídeo (11 caracteres) nem um link do "
                                                           "YouTube"))
            continue
        if vid not in respostas:
            respostas[vid] = consultar(vid)
        status, dados = respostas[vid]
        titulo = str(dados.get("title") or "") or None
        autor = str(dados.get("author_name") or "") or None
        author_url = str(dados.get("author_url") or "") or None
        linha.update(http=status, leitura=leitura(status), titulo=titulo, canal=autor, author_url=author_url)
        if status != 200:
            achados.append(achado("ERRO", vid, leitura(status)))
            continue
        confere: bool | None = None
        if canal:
            confere = mesmo_canal(author_url or "", canal)
            linha["mesmo_canal"] = confere
            if confere is False:
                achados.append(achado("ERRO", vid, f"é de outro canal: {autor or author_url or '?'}"))
                continue
            if confere is None:
                achados.append(achado("INFO", vid, f"não deu para comparar com o canal {canal}: o endereço do autor é "
                                                   f"{author_url or 'vazio'}"))
        mensagem = f"existe: {titulo or '(sem título)'}" + ("; do canal certo" if confere else "")
        achados.append(achado("OK", vid, mensagem))
    return linhas, achados


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("entradas", nargs="*", metavar="ID_OU_LINK", help="IDs ou links de vídeo")
    p.add_argument("--lista", help="arquivo com um ID ou link por linha (# é comentário)")
    p.add_argument("--canal", help="canal esperado: handle sem arroba, link do canal ou ID UC\u2026")
    p.add_argument("--json", help="grava a tabela e os achados neste arquivo JSON")
    a = p.parse_args()
    entradas = [e for e in a.entradas if e.strip()]
    if a.lista:
        try:
            entradas += ler_lista(a.lista)
        except OSError as e:
            p.error(f"--lista: não abri {a.lista} ({e.strerror or e})")
        except UnicodeDecodeError:
            p.error(f"--lista: {a.lista} não está em UTF-8")
    if not entradas:
        p.error("informe ao menos um ID ou link de vídeo, ou --lista")

    linhas, achados = conferir_entradas(entradas, a.canal)
    tabela = tabela_md(["Entrada", "ID", "HTTP", "Leitura", "Título", "Canal"],
                       [[_curto(v["entrada"], 80), v["id"] or "\u2014", "\u2014" if v["http"] is None else v["http"],
                         v["leitura"], v["titulo"] or "\u2014", v["canal"] or "\u2014"] for v in linhas])
    texto, codigo = relatorio_achados(achados, "Achados")
    print("# Vídeos conferidos pelo oEmbed público\n")
    print(tabela)
    print()
    print(texto)
    print("\nO oEmbed responde 200 para vídeo público ou não listado. Copie os IDs do Studio; não digite à mão.")
    if a.json:
        salvar_json(a.json, {"carimbo": carimbo(), "canal": a.canal, "videos": linhas, "achados": achados})
    return codigo


if __name__ == "__main__":
    sys.exit(main())
