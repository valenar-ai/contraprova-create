"""Empacota a pasta da skill num .zip com a pasta na raiz e confere o resultado.

Os bytes saem iguais em qualquer sistema: sem compressão, data fixa, ordem fixa e permissões fixas.

python -I empacotar.py <pasta da skill> <arquivo .zip de saída>
"""
from __future__ import annotations

import os
import sys
import zipfile

FORA_DIRS = {"__pycache__", ".git", ".pytest_cache"}
FORA_ARQS = {".DS_Store", "Thumbs.db", "desktop.ini"}
FORA_EXT = {".pyc", ".pyo", ".tmp"}
TEXTO_EXT = {".md", ".py", ".json", ".csv", ".tsv", ".yaml", ".yml", ".txt"}
DATA = (2026, 12, 8, 0, 0, 0)


def arquivos(raiz: str) -> list[str]:
    saida = []
    for pasta, dirs, nomes in os.walk(raiz):
        dirs[:] = sorted(d for d in dirs if d not in FORA_DIRS)
        for nome in sorted(nomes):
            if nome in FORA_ARQS or os.path.splitext(nome)[1].lower() in FORA_EXT or nome.startswith("."):
                continue
            saida.append(os.path.join(pasta, nome))
    return saida


def main() -> int:
    raiz, destino = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    nome_pasta = os.path.basename(raiz)
    problemas = []
    lista = arquivos(raiz)
    skill_mds = [f for f in lista if os.path.basename(f) == "SKILL.md"]
    if [os.path.relpath(f, raiz) for f in skill_mds] != ["SKILL.md"]:
        problemas.append(f"SKILL.md tem de existir só na raiz: {skill_mds}")
    for f in lista:
        b = open(f, "rb").read()
        if os.path.splitext(f)[1].lower() in TEXTO_EXT:
            if b"\r" in b:
                problemas.append(f"CR (quebra de linha Windows) em {f}")
            if b.startswith(b"\xef\xbb\xbf"):
                problemas.append(f"BOM em {f}")
            try:
                b.decode("utf-8")
            except UnicodeDecodeError:
                problemas.append(f"não é UTF-8: {f}")
    if problemas:
        print("NÃO EMPACOTADO:\n  " + "\n  ".join(problemas))
        return 1
    tmp = destino + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED) as z:
        for f in lista:
            rel = os.path.relpath(f, raiz).replace(os.sep, "/")
            info = zipfile.ZipInfo(f"{nome_pasta}/{rel}", date_time=DATA)
            info.compress_type = zipfile.ZIP_STORED
            info.create_system = 3
            info.external_attr = 0o644 << 16
            z.writestr(info, open(f, "rb").read())
    os.replace(tmp, destino)
    with zipfile.ZipFile(destino) as z:
        nomes = z.namelist()
        raizes = {n.split("/")[0] for n in nomes}
        total = sum(i.file_size for i in z.infolist())
        teste = z.testzip()
    print(f"zip: {destino}")
    print(f"arquivos: {len(nomes)} | raiz: {sorted(raizes)} | descompactado: {total / 1e6:.2f} MB | "
          f"compactado: {os.path.getsize(destino) / 1e6:.2f} MB | CRC: {'ok' if teste is None else 'FALHOU em ' + teste}")
    return 0 if raizes == {nome_pasta} and teste is None else 1


if __name__ == "__main__":
    sys.exit(main())
