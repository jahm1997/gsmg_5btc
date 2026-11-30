#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probar cada ventana de 32 bytes de cosmic_decrypted_1327.bin y chain4_unmasked.bin
como clave privada candidata (big y little endian), contra el punto P del premio."""
from ecdsa import SECP256k1

n = SECP256k1.order
G = SECP256k1.generator
PX = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
PY = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

def is_key(k):
    if not (0 < k < n): return False
    P = k * G
    return P.x() == PX and P.y() == PY

base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def scan_file(path, label):
    data = open(path, 'rb').read()
    print(f"\n=== {label}: {len(data)} bytes ===")
    for off in range(0, len(data) - 31):
        chunk = data[off:off+32]
        for endian in ('big', 'little'):
            k = int.from_bytes(chunk, endian)
            if is_key(k):
                print(f"🎉🎉 CLAVE ENCONTRADA en {label} offset {off} ({endian}): {k:064x}")
                return True
    print(f"  {label}: ninguna ventana de 32 bytes es la clave.")
    return False

found = False
found |= scan_file(base + "\\cosmic_decrypted_1327.bin", "cosmic_decrypted_1327.bin")
# chain4_unmasked es 'Salted__'+salt+ct; probamos también sus ventanas (por si acaso)
found |= scan_file(base + "\\chain4_unmasked.bin", "chain4_unmasked.bin")
print("\nResultado:", "🎉 ¡CLAVE ENCONTRADA!" if found else "no se encontró la clave en las ventanas de 32 bytes.")
