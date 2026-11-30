#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 161: Prueba exhaustiva de bases numéricas en dbbi y faed.
Si agda y cfob se decodificaron como base 10 -> base 16 -> ASCII,
probamos todas las interpretaciones de cero (b=0, a=0, o ausente)
y bases 9, 10, 11 sobre dbbi (91) y bloques de faed (570).
"""
import json, base64, hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

with open('puzzles/gsmg_5btc/bloques_salphaseion.json', 'r') as f:
    data = json.load(f)

dbbi = data['dbbi']
faed = data['faed']

def int_to_hex_ascii(num):
    h = hex(num)[2:]
    if len(h) % 2 != 0:
        h = '0' + h
    try:
        raw = bytes.fromhex(h)
        printable = sum(1 for b in raw if 32 <= b < 127 or b in (10, 13))
        ratio = printable / len(raw)
        return raw, ratio
    except:
        return None, 0.0

# 1. Probar sustituciones de a..i en dbbi
# Caso A: a=1..i=9 excepto una letra = 0 (por ejemplo b=0, a=0, i=0)
print("[*] Evaluando dbbi como entero decimal con sustitución de un cero...")
for zero_char in 'abcdefghi':
    mapping = {}
    val = 1
    for c in 'abcdefghi':
        if c == zero_char:
            mapping[c] = '0'
        else:
            mapping[c] = str(val)
            val += 1
    
    digits = ''.join(mapping[c] for c in dbbi)
    num = int(digits)
    raw, ratio = int_to_hex_ascii(num)
    if ratio > 0.55:
        print(f"  [+] dbbi ({zero_char}=0): ratio={ratio:.2f} | raw={raw[:40]}")

# Caso B: Base 9 pura (dígitos 0..8)
print("[*] Evaluando dbbi en Base 9 pura...")
for perm in [
    {c: i for i, c in enumerate('abcdefghi')}, # a=0..i=8
    {c: i for i, c in enumerate('bacdefghi')}, # b=0
    {c: (ord(c) - ord('a')) for c in 'abcdefghi'}
]:
    num = 0
    for c in dbbi:
        num = num * 9 + perm[c]
    raw, ratio = int_to_hex_ascii(num)
    if ratio > 0.55:
        print(f"  [+] dbbi base 9: ratio={ratio:.2f} | raw={raw[:40]}")

# Caso C: Bijective Base 9 (dígitos 1..9 sin cero)
print("[*] Evaluando dbbi en Bijective Base 9 (1..9 sin cero)...")
num = 0
for c in dbbi:
    digit = ord(c) - ord('a') + 1 # 1..9
    num = num * 9 + digit
raw, ratio = int_to_hex_ascii(num)
print(f"  dbbi bijective base 9: ratio={ratio:.2f} | raw={raw[:40]}")

# Caso D: Partes de dbbi separadas por 'b' convertidas a enteros
print("\n[*] Evaluando las partes de dbbi (separadas por b) como enteros base 16...")
parts = [p for p in dbbi.split('b') if p]
for idx, p in enumerate(parts):
    # mapeo standard a=1..i=9
    digs = ''.join(str(ord(c) - ord('a') + 1) for c in p)
    n = int(digs)
    h = hex(n)[2:]
    if len(h) % 2 != 0: h = '0' + h
    try:
        t = bytes.fromhex(h).decode('ascii')
        print(f"  Part {idx} ({p}) -> num {n} -> hex {h} -> ASCII: {t!r}")
    except:
        pass

