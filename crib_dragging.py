#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Crib-dragging sobre los 54 tokens de dbbi: buscar palabras conocidas
(yingyang, ying yang, yinyang, salvation, theone, etc.) y derivar sustitución."""
import json, itertools, string

dbbi = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["dbbi"]
M = dict(zip('abcdefghi','123456789'))
digits=[int(M[c]) for c in dbbi]
S={2,3,5,7}; tokens=[]; i=0
while i<len(digits):
    d=digits[i]
    if d in S and i+1<len(digits): tokens.append(d*10+digits[i+1]); i+=2
    else: tokens.append(d); i+=1
print(f"{len(tokens)} tokens")

# cribs (normalizadas, solo letras)
cribs = ["yingyang","ying yang","yinyang","yin yang","ying-yang",
         "salvation","theone","the one","causality","matrix","half","better",
         "yellowblueprimes","yinyang86","promised","giveaway"]

def crib_fit(tokens, crib):
    """intenta colocar crib en cada posición; devuelve (pos, map) si consistente."""
    L = len(crib)
    results = []
    for pos in range(0, len(tokens)-L+1):
        mp = {}
        ok = True
        for j,ch in enumerate(crib):
            t = tokens[pos+j]
            if t in mp and mp[t] != ch:
                ok = False; break
            mp[t] = ch
        if ok:
            results.append((pos, mp))
    return results

print("\n=== crib-dragging ===")
for crib in cribs:
    fits = crib_fit(tokens, crib)
    if fits:
        for pos, mp in fits:
            # mostrar el descifrado parcial
            partial = ''.join(mp.get(t,'?') for t in tokens)
            print(f"  '{crib}' en pos {pos}: {partial}")
    else:
        print(f"  '{crib}': sin encaje consistente")

# estadística: token más frecuente y su letra si aparece en alguna crib
from collections import Counter
print(f"\nFrecuencias: {Counter(tokens).most_common(26)}")
