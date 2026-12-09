"""Famílias de tema nos títulos dos concorrentes: n, mediana, máximo, quem domina e a mediana sem o canal dominante.

Uso:
  python -I familias.py --dados dados/concorrentes/raw --familias familias.json --saida dados/familias
  python -I familias.py --dados dados/concorrentes/raw --familias familias.json --excluir CanalGeneralista --saida ...
  python -I familias.py --dados dados/referencia/videos.csv --familias familias.json --saida ...

--dados     pasta com <handle>_videos.json (saída do concorrentes.py) ou um videos.csv (colunas titulo, views e,
            se houver, canal)
--familias  JSON {"nome da família": "regex"} (aplicada ao título, sem diferenciar maiúsculas; modelo em
            assets/exemplos/familias.json)
--excluir   trecho do nome do arquivo a deixar de fora (repetível): canal generalista, fora do nicho

O relatório lista os canais que entraram e os excluídos: diga isso em todo número que usar. A coluna "sem o
dominante" refaz a mediana sem o canal que mais aparece na família, porque um canal sozinho pode puxar o número.
"""
from __future__ import annotations

import argparse
import csv
import glob
import os
import statistics as st
import re
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import ler_json, num, preparar_saida, salvar_json, salvar_texto, tabela_md  # noqa: E402


def carregar(dados: str, excluir: list[str]) -> tuple[list[dict[str, Any]], list[str]]:
    videos: list[dict[str, Any]] = []
    canais: list[str] = []
    if os.path.isfile(dados) and dados.lower().endswith(".csv"):
        with open(dados, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if r.get("views") not in (None, ""):
                    videos.append({"title": r.get("titulo") or "", "view_count": int(float(r["views"])),
                                   "ch": r.get("canal") or "?"})
        canais = sorted({v["ch"] for v in videos})
        return videos, canais
    for f in sorted(glob.glob(os.path.join(dados, "*_videos.json"))):
        if any(x.lower() in os.path.basename(f).lower() for x in excluir):
            continue
        try:
            d = ler_json(f) or {}
        except ValueError:
            continue
        es = [e for e in d.get("entries") or [] if e.get("view_count") is not None]
        nome = d.get("channel") or os.path.basename(f)[: -len("_videos.json")]
        if es:
            canais.append(nome)
        for e in es:
            videos.append({"title": e.get("title") or "", "view_count": e["view_count"], "ch": nome})
    return videos, canais


def familias(videos: list[dict[str, Any]], regras: dict[str, str]) -> list[dict[str, Any]]:
    saida = []
    for nome, rx in regras.items():
        L = [v for v in videos if re.search(rx, v["title"], re.I)]
        if not L:
            saida.append({"familia": nome, "n": 0, "mediana": None, "max": None, "canais": {},
                          "mediana_sem_dominante": None})
            continue
        por_canal: dict[str, int] = {}
        for v in L:
            por_canal[v["ch"]] = por_canal.get(v["ch"], 0) + 1
        ordem = sorted(por_canal.items(), key=lambda x: -x[1])
        dominante = ordem[0][0]
        sem = [v["view_count"] for v in L if v["ch"] != dominante]
        saida.append({"familia": nome, "n": len(L), "mediana": int(st.median(v["view_count"] for v in L)),
                      "max": max(v["view_count"] for v in L), "canais": dict(ordem[:3]),
                      "mediana_sem_dominante": int(st.median(sem)) if sem else None})
    return saida


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dados", required=True)
    p.add_argument("--familias", required=True)
    p.add_argument("--excluir", action="append", default=[])
    p.add_argument("--saida", required=True)
    a = p.parse_args()
    videos, canais = carregar(a.dados, a.excluir)
    if not videos:
        print("nenhum vídeo com views em", a.dados)
        return 1
    regras: dict[str, str] = ler_json(a.familias)
    geral = int(st.median(v["view_count"] for v in videos))
    res = familias(videos, regras)
    salvar_json(os.path.join(a.saida, "familias.json"), {"canais": canais, "total": len(videos), "mediana_geral": geral,
                                                          "excluidos": a.excluir, "familias": res})
    linhas = [[r["familia"], r["n"], num(r["mediana"]), num(r["mediana_sem_dominante"]), num(r["max"]),
               ", ".join(f"{c} ({n})" for c, n in r["canais"].items()) or "—"]
              for r in sorted(res, key=lambda r: -(r["mediana"] or -1))]
    texto = "\n".join([
        f"# Famílias de tema ({num(len(videos))} vídeos, {len(canais)} canais)", "",
        f"Canais: {', '.join(canais)}. Excluídos por nome de arquivo: {', '.join(a.excluir) or 'nenhum'}.",
        f"Mediana geral: {num(geral)} views [CÁLCULO]. Um vídeo pode estar em mais de uma família. Abra a família por "
        "formato antes de decidir: a média de uma família não diz qual formato fazer.", "",
        tabela_md(["Família", "n", "Mediana", "Sem o dominante", "Máx.", "Quem domina"], linhas), ""])
    salvar_texto(os.path.join(a.saida, "familias.md"), texto)
    print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
