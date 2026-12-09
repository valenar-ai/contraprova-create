"""Confere título, descrição, tags e capítulos de um vídeo, e a descrição e as palavras-chave do canal.

Uso:
  python -I conferir_textos.py --arquivo episodios/ep01/metadados.md
  python -I conferir_textos.py --titulo "..." --descricao desc.txt --tags "a, b, c" --duracao 12:34 --sem-avancados
  python -I conferir_textos.py --descricao-canal canal.txt --palavras-chave "termo um, termo dois"

O metadados.md tem seções de nível 2: "## Título", "## Descrição", "## Tags", "## Duração", "## Descrição do canal" e
"## Palavras-chave do canal" (acento e caixa não importam). Cada seção vai até o próximo "## "; o que estiver entre
<!-- e --> é ignorado (o modelo orienta por esses comentários). O que vier na linha de comando vale por cima do arquivo.
--descricao e --descricao-canal são caminhos de arquivo; --titulo, --tags e --palavras-chave são o próprio texto.
--duracao confere o fim dos capítulos; --sem-avancados diz que o canal ainda não tem os recursos avançados.

Caracteres contados como o Python conta (len). Tags pela regra da API do YouTube: soma dos tamanhos, mais 1 por
separador, mais 2 por tag com espaço (conta como se viesse entre aspas); o total vai até 500. Sai com 1 se houver ERRO.
"""
from __future__ import annotations

import argparse
import os
import re
import string
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import achado, num, preparar_saida, relatorio_achados, salvar_json  # noqa: E402

TITULO_MAX = 100
DESCRICAO_MAX = 5000
TOPO_BUSCA = 150          # caracteres do começo da descrição que aparecem na busca
HASHTAGS_MAX = 60         # com mais que isso o YouTube ignora todas
HASHTAGS_RECOMENDADAS = 3  # só 3 aparecem acima do título; recomendação desta skill
TAGS_MAX = 500            # regra da API: separadores e aspas entram na conta
TAGS_RECOMENDADAS = (12, 20)  # recomendação desta skill
CAPITULOS_MIN = 3
CAPITULO_MIN_S = 10
DESCRICAO_CANAL_MAX = 1000
PALAVRAS_CHAVE_MAX = 500

RODAPE = ("Limites lidos em 08/12/2026: answer/57404 (título e descrição), documentação da API do YouTube (tags; "
          "descrição e palavras-chave do canal), answer/6390658 (hashtags) e answer/9884579 (capítulos). Reabra antes "
          "de decidir.")

# nome da seção já sem acento, caixa e pontuação (veja _chave) → campo
_SECOES = {
    "titulo": "titulo",
    "descricao": "descricao",
    "tags": "tags",
    "duracao": "duracao",
    "descricao do canal": "descricao_canal",
    "palavras chave do canal": "palavras_chave",
}
_CAMPOS_CONFERIVEIS = ("titulo", "descricao", "tags", "descricao_canal", "palavras_chave")
_COMENTARIO = r"<!--(?:(?!-->).)*-->"  # não atravessa o "-->" de outro comentário
_SECAO = re.compile(r"^ {0,3}##[ \t]+(.*?)[ \t#]*$")
_TEMPO = re.compile(r"^\s*((?:\d{1,2}:)?\d{1,2}:\d{2})\b(.*)$")
_DURACAO = re.compile(r"(?:(\d+):)?(\d{1,2}):(\d{2})")
_HASHTAG = re.compile(r"(?<!\w)#\w+")
_LINK = re.compile(r"https?://[\w-]", re.I)  # com endereço depois: "escreva sem https://" não é link
_DIGITO = re.compile(r"\d")
_SEPARADORES = " \t-\u2013\u2014|:"  # entre a marca de tempo e o rótulo: espaço, hífen, meia-risca, travessão, | e :
_PONTUACAO = string.punctuation + "\u2018\u2019\u201c\u201d\u00ab\u00bb\u2026\u00bf\u00a1\u2013\u2014"
_MARCADOR_LISTA = re.compile(r"^[-*\u2022]\s+")


# ------------------------------------------------------------------------------------------------------- leitura

def _chave(nome: str) -> str:
    """Seção sem acento, caixa, parênteses e pontuação: 'Palavras-chave do canal:' → 'palavras chave do canal'."""
    sem_acento = "".join(c for c in unicodedata.normalize("NFKD", nome) if not unicodedata.combining(c))
    texto = re.sub(r"\(.*?\)", " ", sem_acento.casefold())
    texto = re.sub(r"[-_*`:.]+", " ", texto)
    return " ".join(texto.split())


def ler_metadados(texto: str) -> dict[str, str]:
    """Campos do metadados.md: titulo, descricao, tags, duracao, descricao_canal e palavras_chave.

    Só entram as seções presentes e não vazias. Comentários <!-- ... --> (podem ocupar várias linhas) somem antes; a
    linha que só tinha comentário some inteira. Seção repetida: vale a primeira preenchida."""
    texto = texto.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    texto = re.sub(rf"^[ \t]*{_COMENTARIO}[ \t]*(?:\n|\Z)", "", texto, flags=re.M | re.S)
    texto = re.sub(_COMENTARIO, "", texto, flags=re.S)
    blocos: list[tuple[str | None, list[str]]] = []
    for linha in texto.split("\n"):
        m = _SECAO.match(linha)
        if m:
            blocos.append((_SECOES.get(_chave(m.group(1))), []))  # seção desconhecida também encerra a anterior
        elif blocos:
            blocos[-1][1].append(linha)
    campos: dict[str, str] = {}
    for chave, linhas in blocos:
        conteudo = "\n".join(linhas).strip()
        if chave and conteudo and chave not in campos:
            campos[chave] = conteudo
    return campos


def segundos(texto: str) -> int:
    """'1:02:03' → 3723; '12:34' → 754; '0:05' → 5. Fora de H:MM:SS ou M:SS (ou com 60 s ou 60 min) → ValueError."""
    m = _DURACAO.fullmatch(texto.strip())
    if not m:
        raise ValueError(f"tempo fora do formato H:MM:SS ou M:SS: {texto!r}")
    horas, minutos, segs = int(m.group(1) or 0), int(m.group(2)), int(m.group(3))
    if segs >= 60 or (m.group(1) is not None and minutos >= 60):
        raise ValueError(f"tempo impossível: {texto!r}")
    return horas * 3600 + minutos * 60 + segs


def _tempo(total: int) -> str:
    """754 → '12:34'; 3723 → '1:02:03'; 0 → '00:00'."""
    horas, resto = divmod(total, 3600)
    minutos, segs = divmod(resto, 60)
    return f"{horas}:{minutos:02d}:{segs:02d}" if horas else f"{minutos:02d}:{segs:02d}"


def _linhas_de_tempo(descricao: str) -> list[tuple[str, str, str]]:
    """(linha, marca, resto) de cada linha que começa com marca de tempo."""
    saida: list[tuple[str, str, str]] = []
    for linha in descricao.splitlines():
        m = _TEMPO.match(linha)
        if m:
            saida.append((linha.strip(), m.group(1), m.group(2)))
    return saida


def capitulos(descricao: str) -> list[tuple[int, str]]:
    """(início em segundos, rótulo) de cada linha da descrição que começa com marca de tempo.

    O rótulo é o resto da linha sem os separadores do começo (" - ", " – ", " — ", "|", ":"). Marca impossível (0:75)
    fica de fora; conferir_descricao aponta essa linha."""
    caps: list[tuple[int, str]] = []
    for _linha, marca, resto in _linhas_de_tempo(descricao):
        try:
            caps.append((segundos(marca), resto.lstrip(_SEPARADORES).strip()))
        except ValueError:
            continue
    return caps


def separar_tags(texto: str) -> list[str]:
    """Tags separadas por vírgula ou quebra de linha, sem espaços nas pontas e sem as vazias. Marcador de lista no
    começo ("- ", "* ", "• ") sai, para aceitar a seção ## Tags escrita como lista."""
    tags: list[str] = []
    for parte in re.split(r"[,\n]", texto.replace("\r", "\n")):
        tag = _MARCADOR_LISTA.sub("", parte.strip()).strip()
        if tag:
            tags.append(tag)
    return tags


def custo_tags(tags: list[str]) -> int:
    """Caracteres das tags pela regra da API do YouTube (limite de 500): cada separador conta 1 e a tag com espaço
    conta como se viesse entre aspas (+2)."""
    return sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)


# -------------------------------------------------------------------------------------------------------- regras

def _tem_problema(achados: list[dict[str, str]]) -> bool:
    return any(a["nivel"] in ("ERRO", "AVISO") for a in achados)


def _caixa_alta(titulo: str) -> list[str]:
    """Palavras só de letras, com 3 ou mais, todas maiúsculas (a pontuação em volta não conta)."""
    palavras: list[str] = []
    for bruta in titulo.split():
        palavra = bruta.strip(_PONTUACAO)
        if len(palavra) >= 3 and palavra.isalpha() and palavra.isupper():
            palavras.append(palavra)
    return palavras


def conferir_titulo(titulo: str) -> list[dict[str, str]]:
    campo = "título"
    if not titulo.strip():
        return [achado("ERRO", campo, "título vazio")]
    a: list[dict[str, str]] = []
    n = len(titulo)
    linhas = titulo.strip().splitlines()
    if len(linhas) > 1:
        a.append(achado("ERRO", campo, f"o título tem de caber numa linha só (veio com {num(len(linhas))} linhas)"))
    if n > TITULO_MAX:
        a.append(achado("ERRO", campo, f"{num(n)} caracteres (máx. {num(TITULO_MAX)})"))
    if "<" in titulo or ">" in titulo:
        a.append(achado("ERRO", campo, "< e > não são aceitos"))
    caixa = _caixa_alta(titulo)
    if len(caixa) > 1:
        a.append(achado("AVISO", campo, f"{num(len(caixa))} palavras em CAIXA ALTA ({', '.join(caixa)}); "
                                        "recomendação desta skill: no máximo 1 palavra em CAIXA ALTA"))
    if _DIGITO.search(titulo):
        a.append(achado("INFO", campo, "número no título: confira a fonte e se o vídeo entrega"))
    if not _tem_problema(a):
        a.insert(0, achado("OK", campo, f"{num(n)} caracteres"))
    return a


def conferir_descricao(descricao: str, sem_avancados: bool = False,
                       duracao_s: int | None = None) -> list[dict[str, str]]:
    campo = "descrição"
    if not descricao.strip():
        return [achado("AVISO", campo, "descrição vazia: o começo dela aparece na busca e embaixo do vídeo")]
    a: list[dict[str, str]] = []
    n = len(descricao)
    if n > DESCRICAO_MAX:
        a.append(achado("ERRO", campo, f"{num(n)} caracteres (máx. {num(DESCRICAO_MAX)})"))
    if "<" in descricao or ">" in descricao:
        a.append(achado("ERRO", campo, "< e > não são aceitos"))
    topo = " ".join(descricao[:TOPO_BUSCA].split()) + ("\u2026" if n > TOPO_BUSCA else "")
    a.append(achado("INFO", campo, f"topo que aparece na busca: {topo}"))
    hashtags = _HASHTAG.findall(descricao)
    if len(hashtags) > HASHTAGS_MAX:
        a.append(achado("ERRO", campo, f"{num(len(hashtags))} hashtags: com mais de {num(HASHTAGS_MAX)} hashtags o "
                                       "YouTube ignora todas"))
    elif len(hashtags) > HASHTAGS_RECOMENDADAS:
        a.append(achado("AVISO", campo, f"{num(len(hashtags))} hashtags: só até 3 aparecem acima do título; "
                                        "recomendação desta skill: no máximo 3"))
    if sem_avancados and _LINK.search(descricao):
        a.append(achado("AVISO", campo, "link clicável na descrição é recurso avançado; antes dele, escreva o "
                                        "endereço sem https://"))
    for linha, marca, _resto in _linhas_de_tempo(descricao):
        try:
            segundos(marca)
        except ValueError:
            a.append(achado("ERRO", "capítulos", f"marca de tempo impossível: '{linha}'"))
    caps = capitulos(descricao)
    if caps:
        a += conferir_capitulos(caps, duracao_s)
    if not _tem_problema(a):
        a.insert(0, achado("OK", campo, f"{num(n)} caracteres"))
    return a


def conferir_capitulos(caps: list[tuple[int, str]], duracao_s: int | None = None) -> list[dict[str, str]]:
    campo = "capítulos"
    a = [achado("INFO", campo, "capítulos são recurso avançado (exige canal com recursos avançados)")]
    if not caps:
        return a
    if caps[0][0] != 0:
        a.append(achado("ERRO", campo, f"o 1º capítulo tem de começar em 00:00 (começa em {_tempo(caps[0][0])})"))
    if len(caps) < CAPITULOS_MIN:
        quantos = "1 capítulo" if len(caps) == 1 else f"{num(len(caps))} capítulos"
        a.append(achado("ERRO", campo, f"só {quantos}; são precisos pelo menos {CAPITULOS_MIN} capítulos"))
    for (t0, r0), (t1, r1) in zip(caps, caps[1:]):
        if t1 <= t0:
            a.append(achado("ERRO", campo, f"capítulos fora de ordem: '{r1}' ({_tempo(t1)}) vem depois de '{r0}' "
                                           f"({_tempo(t0)}); cada início tem de ser maior que o anterior"))
        elif t1 - t0 < CAPITULO_MIN_S:
            a.append(achado("ERRO", campo, f"capítulo com menos de {CAPITULO_MIN_S} s: '{r0}' ({_tempo(t0)} a "
                                           f"{_tempo(t1)})"))
    if duracao_s:
        for inicio, rotulo in caps:
            if inicio >= duracao_s:
                a.append(achado("ERRO", campo, f"'{rotulo}' começa em {_tempo(inicio)}, no fim do vídeo ou depois "
                                               f"(duração {_tempo(duracao_s)})"))
        ultimo, rotulo_ultimo = caps[-1]
        if duracao_s - CAPITULO_MIN_S < ultimo < duracao_s:
            a.append(achado("ERRO", campo, f"o último capítulo tem menos de {CAPITULO_MIN_S} s: '{rotulo_ultimo}' "
                                           f"({_tempo(ultimo)} a {_tempo(duracao_s)})"))
    for _inicio, rotulo in caps:
        if _DIGITO.search(rotulo):
            a.append(achado("INFO", campo, f"número no rótulo '{rotulo}': tem de bater com a narração e ter fonte"))
    if not _tem_problema(a):
        a.append(achado("OK", campo, f"{num(len(caps))} capítulos"))
    return a


def conferir_tags(tags: list[str]) -> list[dict[str, str]]:
    campo = "tags"
    a: list[dict[str, str]] = []
    custo = custo_tags(tags)
    if custo > TAGS_MAX:
        a.append(achado("ERRO", campo, f"{num(custo)} caracteres pela regra da API (máx. {num(TAGS_MAX)})"))
    vistas: set[str] = set()
    apontadas: set[str] = set()
    repetidas: list[str] = []
    for tag in tags:
        chave = tag.casefold()
        if chave in vistas and chave not in apontadas:
            repetidas.append(tag)
            apontadas.add(chave)
        vistas.add(chave)
    if repetidas:
        a.append(achado("AVISO", campo, f"tags repetidas (sem diferença de caixa): {', '.join(repetidas)}"))
    if not TAGS_RECOMENDADAS[0] <= len(tags) <= TAGS_RECOMENDADAS[1]:
        a.append(achado("INFO", campo, f"{num(len(tags))} tags; a recomendação desta skill é de "
                                       f"{TAGS_RECOMENDADAS[0]} a {TAGS_RECOMENDADAS[1]}, específicas"))
    if not _tem_problema(a):
        a.insert(0, achado("OK", campo, f"{num(len(tags))} tags, custo {num(custo)}"))
    return a


def conferir_descricao_canal(texto: str) -> list[dict[str, str]]:
    campo = "descrição do canal"
    if not texto.strip():
        return [achado("AVISO", campo, "descrição do canal vazia")]
    n = len(texto)
    if n > DESCRICAO_CANAL_MAX:
        return [achado("ERRO", campo, f"{num(n)} caracteres (máx. {num(DESCRICAO_CANAL_MAX)})")]
    return [achado("INFO", campo, f"{num(n)} caracteres")]


def conferir_palavras_chave(texto: str) -> list[dict[str, str]]:
    campo = "palavras-chave do canal"
    n = len(texto)
    if n > PALAVRAS_CHAVE_MAX:
        return [achado("ERRO", campo, f"{num(n)} caracteres (máx. {num(PALAVRAS_CHAVE_MAX)}, pela documentação da "
                                      "API)")]
    return [achado("INFO", campo, f"{num(n)} caracteres")]


# ---------------------------------------------------------------------------------------------------------- main

def _ler_arquivo(p: argparse.ArgumentParser, caminho: str, opcao: str) -> str:
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            return f.read()
    except OSError as e:
        p.error(f"{opcao}: não abri {caminho} ({e.strerror or e}); {opcao} é o caminho de um arquivo")
    except UnicodeDecodeError:
        p.error(f"{opcao}: {caminho} não está em UTF-8; salve de novo como UTF-8")


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--arquivo", help="metadados.md com as seções ## Título, ## Descrição, ## Tags etc.")
    p.add_argument("--titulo", help="título do vídeo (o texto)")
    p.add_argument("--descricao", help="arquivo com a descrição do vídeo")
    p.add_argument("--tags", help="tags separadas por vírgula (o texto)")
    p.add_argument("--duracao", help="duração do vídeo, H:MM:SS ou M:SS (confere o fim dos capítulos)")
    p.add_argument("--descricao-canal", help="arquivo com a descrição do canal")
    p.add_argument("--palavras-chave", help="palavras-chave do canal, separadas por vírgula (o texto)")
    p.add_argument("--sem-avancados", action="store_true", help="o canal ainda não tem os recursos avançados")
    p.add_argument("--json", help="grava os achados neste arquivo JSON")
    a = p.parse_args()

    campos: dict[str, str] = {}
    if a.arquivo:
        campos.update(ler_metadados(_ler_arquivo(p, a.arquivo, "--arquivo")))
    if a.titulo is not None:
        campos["titulo"] = a.titulo.strip()
    if a.descricao is not None:
        campos["descricao"] = _ler_arquivo(p, a.descricao, "--descricao").strip()
    if a.tags is not None:
        campos["tags"] = a.tags
    if a.duracao is not None:
        campos["duracao"] = a.duracao
    if a.descricao_canal is not None:
        campos["descricao_canal"] = _ler_arquivo(p, a.descricao_canal, "--descricao-canal").strip()
    if a.palavras_chave is not None:
        campos["palavras_chave"] = a.palavras_chave.strip()
    if not any(k in campos for k in _CAMPOS_CONFERIVEIS):
        if a.arquivo:
            p.error(f"nada para conferir em {a.arquivo}: preencha ## Título, ## Descrição, ## Tags, ## Descrição do "
                    "canal ou ## Palavras-chave do canal")
        p.error("nada para conferir: informe --arquivo, --titulo, --descricao, --tags, --descricao-canal ou "
                "--palavras-chave")

    achados: list[dict[str, str]] = []
    duracao_s: int | None = None
    if "duracao" in campos:
        try:
            duracao_s = segundos(campos["duracao"])
        except ValueError:
            if a.duracao is not None:
                p.error(f"--duracao fora do formato H:MM:SS ou M:SS: {a.duracao}")
            achados.append(achado("ERRO", "duração", f"'{campos['duracao']}' fora do formato H:MM:SS ou M:SS"))
    if "titulo" in campos:
        achados += conferir_titulo(campos["titulo"])
    if "descricao" in campos:
        achados += conferir_descricao(campos["descricao"], a.sem_avancados, duracao_s)
    if "tags" in campos:
        achados += conferir_tags(separar_tags(campos["tags"]))
    if "descricao_canal" in campos:
        achados += conferir_descricao_canal(campos["descricao_canal"])
    if "palavras_chave" in campos:
        achados += conferir_palavras_chave(campos["palavras_chave"])
    texto, codigo = relatorio_achados(achados, "Conferência dos textos")
    print(texto)
    print("\n" + RODAPE)
    if a.json:
        salvar_json(a.json, achados)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
