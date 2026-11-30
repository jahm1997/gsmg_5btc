#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 159: insertar CEROS en dbbi/faed (pista de tu walkthrough §9.4).
 Los bloques a-i (1-9) no tienen 'o'(0). Field-decode = digitos -> decimal -> hex -> ascii.
 Probamos insertar 0 en varias posiciones 'indexadas' y ver si sale ASCII.
"""
import json, os, math

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi=d["dbbi"]; faed=d["faed"]
M=str.maketrans("abcdefghi","123456789")
dd=dbbi.translate(M); ff=faed.translate(M)

def field_decode(digits):
    # decimal -> hex -> ascii
    n=int(digits,10)
    hx=hex(n)[2:]
    if len(hx)%2: hx='0'+hx
    return bytes.fromhex(hx)

def printable_ratio(b):
    return sum(1 for x in b if 32<=x<127)/max(1,len(b))

# posiciones de 'o' en agda y cfob (los segmentos que SÍ tienen o=0)
agda_o=[6,31,51]
cfob_o=[2,9,13,14,19,23,24]

def insert_zeros(digits, positions):
    # insertar '0' en las posiciones dadas (0-based, en el string ORIGINAL)
    s=list(digits)
    for p in sorted(positions, reverse=True):
        s.insert(p,'0')
    return ''.join(s)

candidates={
 "dbbi_agda_o": insert_zeros(dd, agda_o),
 "dbbi_cfob_o": insert_zeros(dd, cfob_o),
 "dbbi_both_o": insert_zeros(dd, sorted(agda_o+cfob_o)),
 "faed_agda_o": insert_zeros(ff, agda_o),
 "faed_cfob_o": insert_zeros(ff, cfob_o),
 "faed_both_o": insert_zeros(ff, sorted(agda_o+cfob_o)),
}
# tambien: primos como posiciones (0-based < len)
def prime_positions(n):
    ps=set(); x=2
    while x<n:
        ps.add(x); x+=1
        for y in range(2,int(math.sqrt(x))+1):
            if x%y==0: break
        else: pass
    # rehacer correctamente
    ps=set()
    for x in range(2,n):
        if all(x%y for y in range(2,int(x**0.5)+1)): ps.add(x)
    return sorted(ps)
candidates["dbbi_prime0"]=insert_zeros(dd, prime_positions(len(dd)))
candidates["faed_prime0"]=insert_zeros(ff, prime_positions(len(ff)))

print("=== insertar ceros y field-decode ===")
for name,dig in candidates.items():
    try:
        b=field_decode(dig)
        pr=printable_ratio(b)
        print(f"  {name:16} digits={len(dig)} -> {len(b)} bytes, printable={pr:.0%}")
        if pr>0.7: print(f"     {b[:120]!r}")
    except Exception as e:
        print(f"  {name:16} error {e}")

# tambien: dbbi como base-9 (a->0 .. i->8)
def base9(digits_19):
    # re-map 1-9 -> 0-8
    s=''.join(str(int(c)-1) for c in digits_19)
    return s
print("\n=== base-9 (a->0..i->8) ===")
for name,dig in (("dbbi",dd),("faed",ff)):
    s9=base9(dig)
    try:
        n=int(s9,9); hx=hex(n)[2:]
        if len(hx)%2: hx='0'+hx
        b=bytes.fromhex(hx)
        pr=printable_ratio(b)
        print(f"  {name} base9: {len(s9)} digitos -> {len(b)} bytes, printable={pr:.0%}")
        if pr>0.5: print(f"     {b[:120]!r}")
    except Exception as e:
        print(f"  {name} base9 error {e}")
