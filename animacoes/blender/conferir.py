"""Confere uma animação do Blender: membro atravessando o corpo e corpo abaixo do chão.

Uso: blender -b <animacao.blend> --python animacoes/blender/conferir.py
Sai com "CONFERIDO: nada atravessa" ou a lista de quadros com problema.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6  # noqa: E402

problemas = r6.conferir()
if problemas:
    print(f"CONFERIDO: {len(problemas)} problema(s)")
    for p in problemas:
        print("  ", p)
else:
    print("CONFERIDO: nada atravessa")
