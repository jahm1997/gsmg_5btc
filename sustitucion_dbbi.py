#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tokenizar dbbi y probar alfabetos de sustitución (A-Z, VIC, reverse)."""
import json

dbbi = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))["dbbi"]
M = dict(zip('abcdefghi','123456789'))
digits = [int(M[c]) for c in dbbi]
STRADDLE = {2,3,5,7}
tokens=[]; i=0
while i < len(digits):
    d=digits[i]
    if d in STRADDLE and i+1<len(digits):
        tokens.append(d*10+digits[i+1]); i+=2
    else:
        tokens.append(d); i+=1
unique = sorted(set(tokens))
print(f"{len(tokens)} tokens, {len(unique)} únicos")

def decode(alphabet):
    mp = dict(zip(unique, alphabet))
    return ''.join(mp[t] for t in tokens)

# alfabetos
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
VIC = "FUBCDORALETHINGKYMVPSJQZXW"   # de la fase 3.2.2
VIC_alt = "FUBCDORA.LETHINGKYMVPS.JQZXW".replace('.','')
print(f"\nA-Z  : {decode(AZ)}")
print(f"VIC  : {decode(VIC)}")
print(f"VICr : {decode(VIC[::-1])}")
print(f"Z-A  : {decode(AZ[::-1])}")
# frecuencia de tokens
from collections import Counter
print(f"\nFrecuencia tokens: {Counter(tokens).most_common(10)}")
# los 54 tokens como letras 1:1 (1->A...9->I, 21->J, 22->K...) en orden de aparición
seen=[]; mp2={}
for t in tokens:
    if t not in mp2: mp2[t]=None
# mapear por orden de primera aparición
order=[]
for t in tokens:
    if t not in order: order.append(t)
mp3=dict(zip(order, AZ[:len(order)]))
print(f"\nOrden aparición -> A-Z: {''.join(mp3[t] for t in tokens)}")
