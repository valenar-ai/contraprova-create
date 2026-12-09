"""Roda todos os testes das ferramentas (arquivos teste_*.py desta pasta).

  python -I scripts/testes/rodar.py          (resumo)
  python -I scripts/testes/rodar.py -v       (um teste por linha)

Sem rede e sem dados privados: os testes gravam dados sintéticos numa pasta temporária. Os que precisam de Pillow ou
PyMuPDF são pulados quando eles faltam, e o resumo diz quantos foram pulados.
"""
from __future__ import annotations

import os
import sys
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill

from _comum import preparar_saida  # noqa: E402


def main() -> int:
    preparar_saida()
    verbosidade = 2 if "-v" in sys.argv[1:] else 1
    suite = unittest.TestLoader().discover(AQUI, pattern="teste_*.py", top_level_dir=AQUI)
    resultado = unittest.TextTestRunner(verbosity=verbosidade).run(suite)
    print(f"\n{resultado.testsRun} testes; {len(resultado.failures)} falhas; {len(resultado.errors)} erros; "
          f"{len(resultado.skipped)} pulados.")
    return 0 if resultado.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
