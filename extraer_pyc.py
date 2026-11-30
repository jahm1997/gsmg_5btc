#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Volcar TODOS los strings/bytes/constantes relevantes de los .pyc."""
import marshal, types

def load_pyc(path):
    with open(path, 'rb') as f:
        data = f.read()
    return marshal.loads(data[16:])

def walk(code, depth=0):
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            walk(c, depth+1)
        elif isinstance(c, str) and len(c) > 3:
            print(f"STR({len(c)}): {c!r}")
        elif isinstance(c, bytes):
            print(f"BYTES({len(c)}): {c.hex()}")

base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg\__pycache__"
for name in ["blobs.cpython-311.pyc", "cripto.cpython-311.pyc"]:
    print(f"\n{'='*70}\n{name}\n{'='*70}")
    code = load_pyc(f"{base}\\{name}")
    walk(code)
