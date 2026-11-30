#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extraer dbbi(91) y faed(570) separando por '**' (marcadores bold) del README.
"""
path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\README.md"
lines = open(path, encoding='utf-8').read().splitlines()

soup_line = next(ln for ln in lines if ln.strip().startswith("> d b b i"))
line = soup_line.strip().lstrip('>').strip()

# dividir por '**'  -> partes pares = texto normal, impares = bold
parts = line.split('**')
print(f"{len(parts)} partes al dividir por '**':")
for i, p in enumerate(parts):
    print(f"  part[{i}] ({len(p.split())} tokens): {' '.join(p.split())[:70]}")

# reconstruir los bloques de letras (sin espacios)
def letters(p):
    return ''.join(c for c in p if c in 'abcdefghioz')

# dbbi = primera parte normal (antes del primer **)
dbbi = letters(parts[0])
print(f"\ndbbi = {len(dbbi)} símbolos")
print(f"  {dbbi}")

# faed = la parte normal DESPUÉS del primer bloque bold (abba1)
faed = letters(parts[2]) if len(parts) > 2 else ""
print(f"\nfaed = {len(faed)} símbolos")
print(f"  {faed}")

# abba1 (bold) = matrixsumlist
abba1 = letters(parts[1])
print(f"\nabba1 (bold) = {len(abba1)} símbolos: {abba1}")

# decodificar abba1 como binario a/b (verificación)
bits = ''.join('1' if c=='b' else '0' for c in abba1 if c in 'ab')
txt = ''.join(chr(int(bits[i:i+8],2)) for i in range(0, len(bits)-7, 8))
print(f"  abba1 como binario -> {txt!r}")

# ---- guardar los bloques para análisis ----
import json
with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json", "w") as f:
    json.dump({"dbbi": dbbi, "faed": faed, "abba1": abba1}, f, indent=2)

print("\nLongitudes:", len(dbbi), len(faed), "(esperado 91 y 570)")
