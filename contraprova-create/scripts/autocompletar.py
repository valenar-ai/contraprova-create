"""Coleta o autocompletar do YouTube (e, se pedido, do Google) por mercado e semente, e lê o resultado por semente.

É PROXY DE POPULARIDADE, NÃO VOLUME: mostra o que as pessoas digitam (references/pesquisa.md, seção 4).

Uso:
  python -I autocompletar.py --mercado us:en --mercado gb:en-GB --semente "how to save a" --saida dados/autocompletar
  python -I autocompletar.py --mercado br:pt-BR --sementes sementes.txt --categorias categorias.json --saida ...
  python -I autocompletar.py --offline dados/autocompletar/autocomplete-bruto.json --categorias cat.json --saida ...

  --mercado gl:hl     repetível (ex.: us:en, gb:en-GB, au:en-AU, ca:en-CA, br:pt-BR, pt:pt-PT, mx:es-MX); registre o
                      que usou
  --semente / --sementes arquivo.txt (uma por linha; # comenta)
  --sem-alfabeto      consulta só a semente (o padrão é a semente + " a" … " z")
  --fonte yt|google|ambos (padrão yt)
  --categorias arq.json  {"nome": "regex"}: sugestões únicas cujo trecho DEPOIS da semente cita cada categoria
  --sem-ia            não marca termos de IA (use quando o nicho é sobre IA)

Saídas: autocomplete-bruto.json (cada consulta: URL, sugestões, erro), autocomplete.csv, por-semente.md e .json
(sugestões únicas, consultas vazias, as 10 da semente pura, termos de IA) e contagem.csv (com --categorias).
Categoria nunca deve conter palavra da semente: a ferramenta conta só o trecho depois dela e avisa quando a regex
casa com a própria semente.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import string
import sys
import time
import urllib.parse
from collections import defaultdict
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import (carimbo, http_get, ler_json, num, preparar_saida, salvar_csv, salvar_json,  # noqa: E402
                    salvar_texto, tabela_md)

ESPERAS = (0, 2, 5, 10)  # segundos antes de cada tentativa
RX_IA = r"\b(ai|ia|slop|fake|falso|generated|gerad[oa]s?\s+(?:por|com)\s+ia|chatgpt|artificial)\b"


def url_sugestao(consulta: str, gl: str, hl: str, youtube: bool) -> str:
    p = {"client": "firefox", "q": consulta, "hl": hl, "gl": gl}
    if youtube:
        p["ds"] = "yt"
    return "https://suggestqueries.google.com/complete/search?" + urllib.parse.urlencode(p)


def ler_sugestoes(corpo: str) -> list[str]:
    """A resposta do client=firefox é ["consulta", ["sug1", "sug2", …], …]."""
    dados = json.loads(corpo)
    if not isinstance(dados, list) or len(dados) < 2 or not isinstance(dados[1], list):
        raise ValueError("formato inesperado")
    return [s for s in dados[1] if isinstance(s, str)]


def consultar(consulta: str, gl: str, hl: str, youtube: bool) -> tuple[str, list[str], str | None]:
    url = url_sugestao(consulta, gl, hl, youtube)
    erro = None
    for espera in ESPERAS:
        if espera:
            time.sleep(espera)
        status, corpo, _ = http_get(url)
        if status == 200:
            try:
                return url, ler_sugestoes(corpo), None
            except (ValueError, json.JSONDecodeError) as e:
                erro = f"resposta inválida: {e}"
                break
        erro = f"HTTP {status}" if status else f"sem resposta: {corpo[:80]}"
        if status not in (0, 429, 500, 502, 503):
            break
    return url, [], erro


def consultas_da_semente(semente: str, alfabeto: bool) -> list[str]:
    base = [semente]
    if alfabeto:
        base += [f"{semente} {letra}" for letra in string.ascii_lowercase]
    return base


def resto(sugestao: str, semente: str) -> str:
    """O trecho da sugestão depois da semente. Se a sugestão não começa pela semente, a sugestão inteira."""
    s, p = sugestao.lower().strip(), semente.lower().strip()
    return s[len(p):].strip() if s.startswith(p) else s


def ler_por_semente(dados: list[dict[str, Any]], rx_ia: str | None) -> list[dict[str, Any]]:
    """Uma linha por mercado × fonte × semente: consultas, vazias, erros, sugestões únicas, as 10 da semente pura e os
    termos de IA (ex.: "nicho ai", "fake"), sinal de que o público já percebe o padrão de IA no nicho."""
    por: dict[tuple[str, str, str], dict[str, Any]] = {}
    for d in dados:
        k = (d["mercado"], d["fonte"], d["semente"])
        o = por.setdefault(k, {"consultas": 0, "vazias": 0, "erros": 0, "sugs": set(), "pura": [], "ia": set()})
        o["consultas"] += 1
        o["erros"] += bool(d.get("erro"))
        o["vazias"] += (not d["sugestoes"] and not d.get("erro"))
        o["sugs"].update(d["sugestoes"])
        if d["consulta"].strip().lower() == d["semente"].strip().lower():
            o["pura"] = d["sugestoes"][:10]
        if rx_ia:
            o["ia"].update(s for s in d["sugestoes"] if re.search(rx_ia, resto(s, d["semente"]), re.I))
    return [{"mercado": m, "fonte": f, "semente": s, "consultas": o["consultas"], "vazias": o["vazias"],
             "erros": o["erros"], "unicas": len(o["sugs"]), "pura": o["pura"], "ia": sorted(o["ia"])}
            for (m, f, s), o in por.items()]


def avisos_de_categoria(categorias: dict[str, str], sementes: list[str]) -> list[str]:
    """Categorias cuja regex casa com a própria semente: contariam a semente, não o tema."""
    return [f"a categoria '{nome}' casa com a semente '{s}'" for nome, rx in categorias.items() for s in sementes
            if re.search(rx, s, re.I)]


def contar_categorias(dados: list[dict[str, Any]], categorias: dict[str, str]) -> list[dict[str, Any]]:
    """Sugestões únicas por mercado × fonte cujo trecho depois da semente casa com cada categoria."""
    por: dict[tuple[str, str], dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for d in dados:
        for s in d["sugestoes"]:
            por[(d["mercado"], d["fonte"])][s].add(d["semente"])
    saida = []
    for (mercado, fonte), sugs in por.items():
        for nome, rx in categorias.items():
            n = sum(1 for s, sementes in sugs.items() if any(re.search(rx, resto(s, sem), re.I) for sem in sementes))
            saida.append({"mercado": mercado, "fonte": fonte, "categoria": nome, "sugestoes_unicas": n,
                          "total_unicas": len(sugs)})
    return saida


def relatorio(linhas: list[dict[str, Any]], inicio: str, fim: str, alfabeto: bool) -> str:
    teto = "a semente pura e com ' a' … ' z' (27 consultas; teto de cerca de 270 sugestões)" if alfabeto else \
        "só a semente pura"
    saida = ["# Autocompletar: leitura por semente", "",
             f"Coleta: {inicio} → {fim}. Proxy de popularidade, não volume. Cada semente foi consultada com {teto}. "
             "Termos de IA e categorias contados só no trecho depois da semente [CÁLCULO].", "",
             tabela_md(["Mercado", "Fonte", "Semente", "Consultas", "Vazias", "Erros", "Sugestões únicas",
                        "Termos de IA"],
                       [[x["mercado"], x["fonte"], x["semente"], x["consultas"], x["vazias"], x["erros"],
                         num(x["unicas"]), len(x["ia"])] for x in linhas]), ""]
    for x in linhas:
        saida.append(f"- **{x['mercado']} · {x['fonte']} · \"{x['semente']}\"**, as 10 da semente pura: "
                     + ("; ".join(x["pura"]) or "nenhuma"))
        if x["ia"]:
            saida.append("  - termos de IA: " + "; ".join(x["ia"][:12]))
    return "\n".join(saida) + "\n"


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mercado", action="append", default=[], help="gl:hl, ex.: us:en (repetível)")
    p.add_argument("--semente", action="append", default=[], help="semente (repetível)")
    p.add_argument("--sementes", help="arquivo com uma semente por linha")
    p.add_argument("--sem-alfabeto", action="store_true")
    p.add_argument("--fonte", choices=("yt", "google", "ambos"), default="yt")
    p.add_argument("--categorias", help="JSON {nome: regex} para contar sugestões por categoria")
    p.add_argument("--sem-ia", action="store_true", help="não marca termos de IA")
    p.add_argument("--pausa", type=float, default=0.3, help="segundos entre consultas (padrão 0,3)")
    p.add_argument("--offline", help="relê um autocomplete-bruto.json salvo, sem consultar a rede")
    p.add_argument("--saida", required=True)
    a = p.parse_args()
    rx_ia = None if a.sem_ia else RX_IA

    if a.offline:
        bruto_arq = ler_json(a.offline)
        dados, inicio, fim = bruto_arq["dados"], bruto_arq.get("coletado_inicio", "?"), bruto_arq.get("coletado_fim", "?")
        alfabeto = not (bruto_arq.get("parametros") or {}).get("sem_alfabeto", False)
    else:
        sementes = list(a.semente)
        if a.sementes:
            with open(a.sementes, encoding="utf-8-sig") as f:
                sementes += [linha.strip() for linha in f if linha.strip() and not linha.lstrip().startswith("#")]
        if not sementes:
            p.error("informe --semente ou --sementes (ou --offline)")
        if not a.mercado:
            p.error("informe ao menos um --mercado gl:hl (ou --offline)")
        mercados = []
        for m in a.mercado:
            if ":" not in m:
                p.error(f"--mercado precisa ser gl:hl, veio {m!r}")
            gl, hl = m.split(":", 1)
            mercados.append((gl.lower(), hl))
        fontes = {"yt": [True], "google": [False], "ambos": [True, False]}[a.fonte]
        inicio, dados, alfabeto = carimbo(), [], not a.sem_alfabeto
        for gl, hl in mercados:
            for semente in sementes:
                for consulta in consultas_da_semente(semente, alfabeto):
                    for youtube in fontes:
                        url, sugs, erro = consultar(consulta, gl, hl, youtube)
                        dados.append({"mercado": f"{gl}:{hl}", "fonte": "youtube" if youtube else "google",
                                      "semente": semente, "consulta": consulta, "url": url, "sugestoes": sugs,
                                      "erro": erro})
                        time.sleep(a.pausa)
        fim = carimbo()
        salvar_json(os.path.join(a.saida, "autocomplete-bruto.json"),
                    {"coletado_inicio": inicio, "coletado_fim": fim, "parametros": vars(a), "dados": dados})

    linhas_csv = [{"mercado": d["mercado"], "fonte": d["fonte"], "semente": d["semente"], "consulta": d["consulta"],
                   "posicao": i, "sugestao": s} for d in dados for i, s in enumerate(d["sugestoes"], 1)]
    salvar_csv(os.path.join(a.saida, "autocomplete.csv"), linhas_csv)
    por_semente = ler_por_semente(dados, rx_ia)
    salvar_json(os.path.join(a.saida, "por-semente.json"), por_semente)
    texto = relatorio(por_semente, inicio, fim, alfabeto)

    if a.categorias:
        cats: dict[str, str] = ler_json(a.categorias)
        sementes_usadas = sorted({d["semente"] for d in dados})
        for aviso in avisos_de_categoria(cats, sementes_usadas):
            print("AVISO:", aviso, "(a contagem usa só o trecho depois da semente)")
        cont = contar_categorias(dados, cats)
        salvar_csv(os.path.join(a.saida, "contagem.csv"), cont)
        texto += "\n## Categorias (trecho depois da semente; sugestões únicas)\n\n" + tabela_md(
            ["Mercado", "Fonte", "Categoria", "Sugestões únicas", "Total de únicas"],
            [[c["mercado"], c["fonte"], c["categoria"], c["sugestoes_unicas"], c["total_unicas"]] for c in cont]) + "\n"
    salvar_texto(os.path.join(a.saida, "por-semente.md"), texto)
    print(texto)

    erros = sum(1 for d in dados if d.get("erro"))
    vazias = sum(1 for d in dados if not d["sugestoes"] and not d.get("erro"))
    print(f"{len(dados)} consultas; {len(linhas_csv)} sugestões; {vazias} vazias; {erros} com erro. "
          "Proxy de popularidade, não volume.")
    return 1 if dados and erros == len(dados) else 0


if __name__ == "__main__":
    sys.exit(main())
