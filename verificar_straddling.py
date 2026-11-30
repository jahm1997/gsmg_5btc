#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificar tokenización straddling checkerboard de dbbi con straddlers {2,3,5,7}."""
import json

dbbi = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["dbbi"]

# a..i -> 1..9
M = dict(zip('abcdefghi', '123456789'))
digits = [int(M[c]) for c in dbbi]
print(f"dbbi -> {len(digits)} dígitos: {''.join(map(str,digits))}")

# straddlers: primos {2,3,5,7}
STRADDLE = {2,3,5,7}

tokens = []
i = 0
while i < len(digits):
    d = digits[i]
    if d in STRADDLE and i+1 < len(digits):
        # token de 2 dígitos: straddler + siguiente
        tokens.append(d*10 + digits[i+1])
        i += 2
    else:
        tokens.append(d)
        i += 1

print(f"\nTokens ({len(tokens)}): {tokens}")
unique = sorted(set(tokens))
print(f"Símbolos únicos ({len(unique)}): {unique}")
print(f"\n¿54 tokens? {len(tokens)==54}")
print(f"¿26 únicos? {len(unique)==26}")

# también probar: straddler consume pero el siguiente dígito puede ser straddler también
# (regla alternativa: solo 2 dígitos, el segundo siempre se consume)
