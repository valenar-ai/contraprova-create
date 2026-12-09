"""Cria a pasta do estudo e do canal novo a partir dos modelos da skill, sem nunca sobrescrever nada.

Uso:
  python -I novo_estudo.py --pasta "C:/Canais" --nome "Plantas de interior"
  python -I novo_estudo.py --pasta ~/canais --nome "Ideia provisória" --slug plantas --minimo-gb 10

Cria <pasta>/canal-<slug>/ com:
  relatorio.md, fontes.md, validacao-pais.md, portao-ideia.md, autorizacoes.md, matriz-nichos.csv   (estudo)
  dados/<ferramenta>/                                         (saída de cada ferramenta; o bruto fica em raw/)
  canal/00-LEIA-ME.md … canal/09-producao-pipeline.md        (pacote do canal escolhido)
  marca/textos.md, marca/marca.json, marca/fonts/ (fontes OFL com a licença), marca/assets/
  episodios/_modelo/ (checagem.tsv, direitos.csv, metadados.md, publicacao.md), producao/, tasks/todo.md e lessons.md
Preenche {{NOME}}, {{SLUG}}, {{DATA}}, {{FUSO}} e {{INICIAIS}} (monograma) nos modelos de texto; em JSON, os valores
entram escapados. Arquivo que já existe é pulado e listado: rodar
de novo completa o que falta e não apaga nada do que você preencheu. Escolha a pasta com o dono: nunca uma pasta de
segredos nem a pasta temporária.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import unicodedata
from datetime import datetime
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import PASTA_ASSETS, RAIZ_SKILL, escrever_atomico, preparar_saida, salvar_texto  # noqa: E402

MAPA = [("estudo", ""), ("canal", "canal"), ("marca", "marca"), ("tasks", "tasks"),
        ("episodio", os.path.join("episodios", "_modelo")), ("skill-producao", "producao")]
PASTAS_VAZIAS = [os.path.join("dados", x) for x in
                 ("referencia", "autocompletar", "concorrentes", "validacao", "familias", "trends", "scripts")] + \
                [os.path.join("marca", "assets"), "producao", "episodios"]
TEXTO = {".md", ".csv", ".tsv", ".json", ".txt", ".yaml", ".yml"}


def slugificar(texto: str) -> str:
    """'Plantas de Interior!' → 'plantas-de-interior' (sem acento, até 40 caracteres)."""
    s = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:40].rstrip("-") or "canal"


def fuso_local() -> str:
    """Deslocamento do fuso desta máquina, ex.: UTC-03:00."""
    d = datetime.now().astimezone().utcoffset()
    minutos = int(d.total_seconds() // 60) if d is not None else 0
    sinal = "+" if minutos >= 0 else "-"
    return f"UTC{sinal}{abs(minutos) // 60:02d}:{abs(minutos) % 60:02d}"


PALAVRAS_MENORES = {"a", "o", "as", "os", "de", "da", "do", "das", "dos", "e", "em", "the", "of", "and", "in", "on"}


def iniciais(texto: str) -> str:
    """Monograma de até 2 letras: 'Plantas de Interior' → 'PI'; 'Canal' → 'CA'."""
    palavras = [p for p in re.findall(r"[^\W\d_]+", texto) if p.lower() not in PALAVRAS_MENORES]
    if not palavras:
        return "CN"
    if len(palavras) == 1:
        return palavras[0][:2].upper()
    return (palavras[0][0] + palavras[1][0]).upper()


def preencher(texto: str, valores: dict[str, str], json_seguro: bool = False) -> str:
    """Troca {{CHAVE}} pelo valor. Em JSON, o valor entra escapado (um nome com aspas não quebra o arquivo)."""
    for chave, valor in valores.items():
        if json_seguro:
            valor = json.dumps(valor, ensure_ascii=False)[1:-1]
        texto = texto.replace("{{" + chave + "}}", valor)
    return texto


def plano(modelos: str, fontes: str, destino: str) -> list[tuple[str, str]]:
    """Pares (origem, destino) de todos os arquivos a criar."""
    pares: list[tuple[str, str]] = []
    for sub, alvo in MAPA:
        base = os.path.join(modelos, sub)
        for raiz, _, arquivos in os.walk(base):
            for nome in sorted(arquivos):
                origem = os.path.join(raiz, nome)
                relativo = os.path.relpath(origem, base)
                pares.append((origem, os.path.join(destino, alvo, relativo)))
    if os.path.isdir(fontes):
        for nome in sorted(os.listdir(fontes)):
            origem = os.path.join(fontes, nome)
            if os.path.isfile(origem):
                pares.append((origem, os.path.join(destino, "marca", "fonts", nome)))
    return pares


def dentro_de(caminho: str, pasta: str) -> bool:
    c, p = os.path.normcase(os.path.abspath(caminho)), os.path.normcase(os.path.abspath(pasta))
    return c == p or c.startswith(p + os.sep)


def criar_estudo(destino: str, valores: dict[str, str], modelos: str | None = None,
                 fontes: str | None = None) -> dict[str, Any]:
    """Cria a árvore em `destino`. Devolve {"criados": [...], "pulados": [...], "pastas": [...]} (caminhos relativos)."""
    modelos = modelos or os.path.join(PASTA_ASSETS, "modelos")
    fontes = fontes or os.path.join(PASTA_ASSETS, "fonts")
    if not os.path.isdir(modelos):
        raise FileNotFoundError(f"modelos não encontrados em {modelos}")
    criados, pulados, pastas = [], [], []
    for sub in PASTAS_VAZIAS:
        caminho = os.path.join(destino, sub)
        if not os.path.isdir(caminho):
            os.makedirs(caminho, exist_ok=True)
            pastas.append(sub)
    for origem, alvo in plano(modelos, fontes, destino):
        rel = os.path.relpath(alvo, destino)
        if os.path.exists(alvo):
            pulados.append(rel)
            continue
        extensao = os.path.splitext(origem)[1].lower()
        if extensao in TEXTO:
            with open(origem, encoding="utf-8") as f:
                salvar_texto(alvo, preencher(f.read(), valores, json_seguro=extensao == ".json"))
        else:
            with escrever_atomico(alvo) as tmp:
                shutil.copyfile(origem, tmp)
        criados.append(rel)
    return {"criados": criados, "pulados": pulados, "pastas": pastas}


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pasta", required=True, help="pasta de trabalho onde nasce canal-<slug>/ (combine com o dono)")
    p.add_argument("--nome", required=True, help="nome provisório da ideia ou do canal")
    p.add_argument("--slug", help="nome curto da pasta (padrão: tirado do --nome)")
    p.add_argument("--minimo-gb", type=float, default=5.0, help="avisa se o disco tiver menos que isto livre (padrão 5)")
    a = p.parse_args()
    pasta = os.path.abspath(os.path.expanduser(a.pasta))
    slug = slugificar(a.slug or a.nome)
    destino = os.path.join(pasta, f"canal-{slug}")
    if dentro_de(destino, RAIZ_SKILL):
        p.error("o estudo não pode nascer dentro da pasta da skill; escolha uma pasta de trabalho com o dono")
    os.makedirs(pasta, exist_ok=True)
    livre_gb = shutil.disk_usage(pasta).free / 1e9
    valores = {"NOME": a.nome, "SLUG": slug, "DATA": datetime.now().strftime("%Y-%m-%d"), "FUSO": fuso_local(),
               "INICIAIS": iniciais(a.nome)}
    r = criar_estudo(destino, valores)
    print(f"Estudo em: {destino}")
    print(f"Criados: {len(r['criados'])} arquivos e {len(r['pastas'])} pastas. Pulados (já existiam): "
          f"{len(r['pulados'])}.")
    for rel in r["pulados"]:
        print("  pulado:", rel)
    if livre_gb < a.minimo_gb:
        print(f"AVISO: só {livre_gb:.1f} GB livres no disco da pasta (mínimo pedido: {a.minimo_gb:g} GB). Vídeo e "
              "render ocupam muito: combine outra pasta com o dono.")
    else:
        print(f"Espaço livre no disco: {livre_gb:.1f} GB.")
    print("Próximo passo: copie as autorizações literais do pedido para autorizacoes.md e abra tasks/todo.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
