"""Diz o que roda neste ambiente antes de começar: Python, yt-dlp, ffmpeg, Pillow, PyMuPDF e acesso à rede.

Uso:
  python -I ambiente.py
  python -I ambiente.py --sem-rede --json ambiente.json

Rode no começo da sessão (SKILL.md, "Abrir a sessão"). Nada é instalado: o que faltar e for preciso pede o OK do dono,
porque instalar é baixar programa de terceiro. Sem acesso ao YouTube (comum na área isolada do app do Claude), siga o
plano B de references/ferramentas.md.
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import platform
import re
import subprocess
import sys
from datetime import date
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import comando_yt_dlp, http_get, preparar_saida, procurar_programa, salvar_json, tabela_md  # noqa: E402

PYTHON_MINIMO = (3, 10)
DIAS_YT_DLP = 90  # o próprio yt-dlp avisa quando a versão passa de 90 dias


def idade_versao(versao: str, hoje: date) -> int | None:
    """Dias desde a data da versão do yt-dlp (AAAA.MM.DD, às vezes com sufixo). None se não for uma data."""
    m = re.match(r"(\d{4})\.(\d{2})\.(\d{2})", versao or "")
    if not m:
        return None
    try:
        return (hoje - date(int(m.group(1)), int(m.group(2)), int(m.group(3)))).days
    except ValueError:
        return None


def versao_yt_dlp() -> str | None:
    cmd = comando_yt_dlp()
    if cmd is None:
        return None
    try:
        r = subprocess.run([*cmd, "--version"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() or None


def tem_modulo(nome: str) -> bool:
    return importlib.util.find_spec(nome) is not None


def checar_rede() -> list[tuple[str, int]]:
    alvos = [("youtube.com", "https://www.youtube.com/robots.txt"),
             ("autocompletar", "https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&q=youtube"),
             ("oEmbed", "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=jNQXAC9IVRw&format=json")]
    return [(nome, http_get(url, timeout=10)[0]) for nome, url in alvos]


def diagnostico(com_rede: bool, hoje: date | None = None) -> list[dict[str, Any]]:
    hoje = hoje or date.today()
    itens: list[dict[str, Any]] = []
    py = sys.version_info
    ok_py = (py.major, py.minor) >= PYTHON_MINIMO
    itens.append({"item": "Python", "situacao": f"{py.major}.{py.minor}.{py.micro} ({platform.system()})",
                  "ok": ok_py, "efeito": "ok" if ok_py else "as ferramentas pedem Python 3.10 ou mais novo"})
    v = versao_yt_dlp()
    if v is None:
        itens.append({"item": "yt-dlp", "situacao": "não encontrado", "ok": False,
                      "efeito": "sem catalogo_canal, concorrentes, validar_pais e o dono no checar_handle"})
    else:
        idade = idade_versao(v, hoje)
        velho = idade is not None and idade > DIAS_YT_DLP
        itens.append({"item": "yt-dlp", "situacao": f"{v}" + (f" ({idade} dias)" if idade is not None else ""),
                      "ok": True, "aviso": velho,
                      "efeito": "versão com mais de 90 dias: funciona, mas se a coleta falhar, atualizar pede o OK do "
                                "dono" if velho else "ok"})
    for exe, efeito in (("ffmpeg", "sem grade de quadros de hook"), ("ffprobe", "sem conferir duração de vídeo")):
        caminho = procurar_programa(exe)
        itens.append({"item": exe, "situacao": "encontrado" if caminho else "não encontrado", "ok": bool(caminho),
                      "efeito": "ok" if caminho else efeito + " (opcional)"})
    for mod, nome, efeito in (("PIL", "Pillow", "sem gerar_marca e folha_contato"),
                              ("fitz", "PyMuPDF", "sem ler PDF no conferir_fontes")):
        presente = tem_modulo(mod)
        itens.append({"item": nome, "situacao": "instalado" if presente else "não instalado", "ok": presente,
                      "efeito": "ok" if presente else efeito + " (opcional)"})
    if com_rede:
        for nome, status in checar_rede():
            ok = status == 200
            itens.append({"item": f"rede: {nome}", "situacao": f"HTTP {status}" if status else "sem resposta",
                          "ok": ok, "efeito": "ok" if ok else "coleta pública indisponível aqui: use o plano B"})
    return itens


def efeito(item: dict[str, Any]) -> str:
    """Texto da coluna Efeito: ok, AVISO (funciona, com ressalva) ou FALTA (não há)."""
    if not item["ok"]:
        return "FALTA: " + item["efeito"]
    if item.get("aviso"):
        return "AVISO: " + item["efeito"]
    return "ok"


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sem-rede", action="store_true", help="não testa o acesso à rede")
    p.add_argument("--json", help="grava o diagnóstico neste arquivo JSON")
    a = p.parse_args()
    itens = diagnostico(not a.sem_rede)
    print(tabela_md(["Item", "Situação", "Efeito"], [[i["item"], i["situacao"], efeito(i)] for i in itens]))
    rede = [i for i in itens if i["item"].startswith("rede:")]
    if rede and not any(i["ok"] for i in rede):
        print("\nSem acesso ao YouTube daqui. Plano B (references/ferramentas.md): pesquisa pelas ferramentas de busca "
              "do assistente, rotulada 'coleta manual', ou o dono roda as ferramentas no computador e manda as saídas.")
    if a.json:
        salvar_json(a.json, itens)
    return 0 if itens[0]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
