"""Checa handles do YouTube: regra oficial básica, resposta da página pública e dono, quando ocupado.

Uso (no PowerShell, @nome sem aspas some sem aviso: escreva sem @ ou entre aspas simples):
  python -I checar_handle.py NomeUm NomeDois OutroNome
  python -I checar_handle.py 'NomeUm' --sem-dono --json handles.json

Leitura (references/marca.md, seção 1):
  404 → não havia canal com esse handle agora. NÃO garante que esteja livre: só o Studio confirma ao reservar.
  200 → ocupado: mostra o dono, se ele tem vídeo público e o título mais recente. Há colisão quando o dono tem vídeo
        público com o mesmo nome ou no mesmo nicho, não importa quando postou.
  3xx, 429, sem resposta → inconclusivo.
Handles não diferenciam maiúsculas de minúsculas (answer/11585688, lida em 08/12/2026).
"""
from __future__ import annotations

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import http_get, preparar_saida, salvar_json, tabela_md, yt_dlp_json  # noqa: E402

PONTAS = "_-.·"


def regra_oficial(handle: str) -> list[str]:
    """Problemas pela regra básica da página oficial (answer/11585688, lida em 08/12/2026). Lista vazia = passa.

    A página aceita letras e números de 75 idiomas, mais _ - . · fora das pontas, de 3 a 30 caracteres, e recusa o
    que pareça URL ou telefone. As duas últimas checagens aqui são aproximações; só o Studio dá a palavra final."""
    h = handle.strip().lstrip("@")
    problemas = []
    if not 3 <= len(h) <= 30:
        problemas.append("tamanho fora de 3–30 caracteres")
    if not re.fullmatch(r"[\w.\-·]+", h):
        problemas.append("caractere não permitido")
    if h and (h[0] in PONTAS or h[-1] in PONTAS):
        problemas.append("começa ou termina com _ - . ·")
    if re.search(r"\.(com|net|org|io|co|tv|br|uk|us|app|dev|me|info|biz)$", h, re.I) or h.lower().startswith("www."):
        problemas.append("parece URL")
    if re.fullmatch(r"\+?\d[\d.\-]{6,}", h):
        problemas.append("parece telefone")
    return problemas


def classificar(status: int, local: str = "") -> str:
    if status == 404:
        return "SEM CANAL AGORA (404 não garante: confirme no Studio)"
    if status == 200:
        return "OCUPADO"
    if 300 <= status < 400:
        return f"INCONCLUSIVO (redirecionou{': ' + local if local else ''})"
    if status == 429:
        return "INCONCLUSIVO (HTTP 429, consultas demais)"
    if status == 0:
        return "INCONCLUSIVO (sem resposta)"
    return f"INCONCLUSIVO (HTTP {status})"


def dono(handle: str) -> str:
    """Nome, inscritos, se tem vídeo público e o título mais recente: a base para julgar colisão."""
    try:
        d = yt_dlp_json(["--flat-playlist", "-J", "-I", "1:3", f"https://www.youtube.com/@{handle}/videos"], timeout=120)
    except RuntimeError as e:
        if "does not have a videos tab" in str(e):
            return "canal sem vídeos públicos (sem aba Vídeos)"
        return f"não identificado ({str(e)[:90]})"
    inscritos = d.get("channel_follower_count")
    nome = d.get("channel") or d.get("uploader") or "?"
    entradas = d.get("entries") or []
    recente = (entradas[0].get("title") or "")[:60] if entradas else ""
    videos = f"tem vídeos públicos; mais recente: \"{recente}\"" if entradas else "sem vídeo público listado"
    return f"{nome} ({inscritos if inscritos is not None else '?'} inscritos); {videos}"


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("handles", nargs="+", help="handles, com ou sem @ (no PowerShell, sem @ ou entre aspas simples)")
    p.add_argument("--sem-dono", action="store_true", help="não consulta o dono dos handles ocupados")
    p.add_argument("--json", help="grava o resultado neste arquivo JSON")
    a = p.parse_args()

    linhas, saida = [], []
    for bruto in a.handles:
        h = bruto.strip().lstrip("@")
        regra = regra_oficial(h)
        status, _, cab = http_get(f"https://www.youtube.com/@{h}", seguir=False)
        leitura = classificar(status, cab.get("Location", "") or cab.get("location", ""))
        quem = dono(h) if status == 200 and not a.sem_dono else ""
        linhas.append([f"@{h}", "ok" if not regra else "; ".join(regra), status, leitura, quem])
        saida.append({"handle": h, "regra": regra, "status": status, "leitura": leitura, "dono": quem})

    print(tabela_md(["Handle", "Regra básica", "HTTP", "Leitura", "Dono (se ocupado)"], linhas))
    print("\n404 é sinal, não garantia. Só o Studio confirma o handle no momento de reservar.")
    if a.json:
        salvar_json(a.json, saida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
