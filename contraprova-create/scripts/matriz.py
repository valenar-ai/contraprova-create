"""Matriz de ideias de canal: confere as notas e a base de cada uma, soma e ordena (references/pesquisa.md, seção 7).

Uso:
  python -I matriz.py --csv matriz-nichos.csv --saida dados/matriz

Colunas obrigatórias: id, ideia, mercado, concorrencia, cpm, dificuldade, replicabilidade e uma base_<critério> para
cada nota (a evidência que sustenta a nota, com o arquivo ou a fonte). Opcionais: nicho, pais, idioma, formato, tipo.
Notas inteiras de 1 a 5. Em concorrência e dificuldade, 5 é o melhor (pouca concorrência, fácil de produzir).
O tipo padrão da nota é "HIPÓTESE ponderada sobre FATOS citados". Separador vírgula ou ponto e vírgula (Excel).
Saídas: matriz.md (ranking, problemas e os lembretes do portão) e matriz-avaliada.csv. Sai com 1 se alguma nota
estiver fora de 1–5 ou sem base. A matriz ordena; quem decide é o dono, e nenhuma projeção de receita entra aqui.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import preparar_saida, salvar_csv, salvar_texto, tabela_md  # noqa: E402

CRITERIOS = ("mercado", "concorrencia", "cpm", "dificuldade", "replicabilidade")
TIPO_PADRAO = "HIPÓTESE ponderada sobre FATOS citados"


def ler_matriz(caminho: str) -> list[dict[str, str]]:
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        amostra = f.read(4096)
        f.seek(0)
        try:
            dialeto = csv.Sniffer().sniff(amostra, delimiters=",;")
        except csv.Error:
            dialeto = csv.excel
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in linha.items()}
                for linha in csv.DictReader(f, dialect=dialeto)]


def avaliar(linhas: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Cada linha ganha as notas como inteiro, o total (/25) e a lista de problemas."""
    saida = []
    for linha in linhas:
        problemas: list[str] = []
        notas: dict[str, int | None] = {}
        for c in CRITERIOS:
            bruto = linha.get(c, "")
            try:
                n = int(bruto)
            except ValueError:
                n = None
            if n is None or not 1 <= n <= 5:
                problemas.append(f"{c}: nota '{bruto}' fora de 1–5")
                n = None
            if not linha.get(f"base_{c}"):
                problemas.append(f"{c}: sem base")
            notas[c] = n
        total = sum(n for n in notas.values() if n is not None) if all(n is not None for n in notas.values()) else None
        saida.append({**linha, **{c: notas[c] for c in CRITERIOS}, "total": total,
                      "tipo": linha.get("tipo") or TIPO_PADRAO, "problemas": problemas})
    return saida


def relatorio(avaliadas: list[dict[str, Any]]) -> str:
    ordem = sorted(avaliadas, key=lambda r: (-(r["total"] if r["total"] is not None else -1), r.get("id", "")))
    linhas = [[i, r.get("id", ""), r.get("ideia", ""), *[r[c] if r[c] is not None else "?" for c in CRITERIOS],
               f"{r['total']}/25" if r["total"] is not None else "—"] for i, r in enumerate(ordem, 1)]
    problemas = [f"- {r.get('id', '?')}: " + "; ".join(r["problemas"]) for r in ordem if r["problemas"]]
    saida = ["# Matriz de ideias", "",
             "Notas de 1 a 5; em concorrência e dificuldade, 5 é o melhor. Tipo das notas: "
             + "; ".join(sorted({r["tipo"] for r in avaliadas})) + ".", "",
             tabela_md(["#", "id", "Ideia", "Mercado", "Concorrência", "CPM", "Dificuldade", "Replicabilidade",
                        "Total"], linhas), ""]
    if problemas:
        saida += ["## Problemas (corrija antes do portão)", *problemas, ""]
    saida += ["## Para o portão da ideia",
              "- Recomendação e 2ª opção, e como combiná-las (ex.: a 2ª como série da 1ª, a testar depois).",
              "- Shorts como braço da ideia longa, não como canal próprio.",
              "- \"O que não está provado\" e nenhuma projeção de receita.",
              "- Tempo e custo por vídeo como [ESTIMATIVA], a medir no piloto antes de fixar a cadência.", ""]
    return "\n".join(saida)


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--csv", required=True)
    p.add_argument("--saida", required=True)
    a = p.parse_args()
    linhas = ler_matriz(a.csv)
    if not linhas:
        print("matriz vazia:", a.csv)
        return 1
    faltam = [c for c in ("id", "ideia", *CRITERIOS) if c not in linhas[0]]
    if faltam:
        print("colunas que faltam:", ", ".join(faltam))
        return 1
    avaliadas = avaliar(linhas)
    texto = relatorio(avaliadas)
    salvar_texto(os.path.join(a.saida, "matriz.md"), texto)
    salvar_csv(os.path.join(a.saida, "matriz-avaliada.csv"),
               [{**{k: v for k, v in r.items() if k != "problemas"}, "problemas": "; ".join(r["problemas"])}
                for r in avaliadas])
    print(texto)
    return 1 if any(r["problemas"] for r in avaliadas) else 0


if __name__ == "__main__":
    sys.exit(main())
