#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 146 (terreno nuevo 2): dbbi = 13x7.
 Barrer TODAS las reglas de bit y transformaciones (xor, add, sub, complemento)
 sobre los 13 bytes resultantes, buscando 13 caracteres legibles.
"""
import os, json, string

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi=d["dbbi"]
print("dbbi:",dbbi,"len",len(dbbi))
assert len(dbbi)==91

groups=[dbbi[i*7:(i+1)*7] for i in range(13)]
print("grupos:",groups)

def to_byte(g, rule):
    bits=''.join(rule(c) for c in g)
    return int(bits,2)

rules={
 "primes1":   lambda c:'1' if c in 'bceg' else '0',
 "primes0":   lambda c:'0' if c in 'bceg' else '1',
 "ae1":       lambda c:'1' if c in 'ae' else '0',
 "vowel":     lambda c:'1' if c in 'aei' else '0',
 "even":      lambda c:'1' if c in 'bdfh' else '0',
 "first":     lambda c:'1' if c in 'abcd' else '0',
}

def printable(s):
    return sum(1 for c in s if 32<=ord(c)<127)

best=[]
for rname,rule in rules.items():
    vals=[to_byte(g,rule) for g in groups]
    # variantes de transformacion
    variants={
        "raw": vals,
        "comp": [127-v for v in vals],
        "xor64": [v^64 for v in vals],
        "xor32": [v^32 for v in vals],
        "xor7F": [v^0x7F for v in vals],
    }
    for vname,vs in variants.items():
        s=''.join(chr(v) if 32<=v<127 else '·' for v in vs)
        sc=printable(s)
        best.append((sc,rname,vname,s,vs))
best.sort(key=lambda x:-x[0])
print(f"\ntop por imprimibles (de {len(best)}):")
for sc,rn,vn,s,vs in best[:15]:
    print(f"  [{sc:2d}/13] {rn:8} {vn:6} -> {s!r}  {vs}")

# tambien: XOR con todos los masks 0..127, buscar 'matrix' o palabras
print("\n=== XOR mask barrido (primes1) ===")
vals=[to_byte(g,rules["primes1"]) for g in groups]
for mask in range(128):
    s=''.join(chr(v^mask) if 32<=v^mask<127 else '·' for v in vals)
    if printable(s)>=12:
        print(f"  mask={mask:3d} ({mask:02x}) -> {s!r}")
