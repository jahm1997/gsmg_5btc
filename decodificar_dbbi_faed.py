#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Descifrar dbbi (91) y faed (570) con el método de los chunks resueltos + variantes."""
import json

bloques = json.load(open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json"))
dbbi = bloques["dbbi"]; faed = bloques["faed"]

def num_to_text(num):
    out = []
    # 1) big-int -> bytes crudo
    b = num.to_bytes((num.bit_length()+7)//8, 'big')
    # 2) hex -> ascii
    h = hex(num)[2:]
    if len(h) % 2: h = '0'+h
    try:
        ascii_h = bytes.fromhex(h).decode('utf-8','replace')
    except Exception:
        ascii_h = None
    return b, ascii_h

def show(label, block):
    print(f"\n========== {label} ({len(block)} sym) ==========")
    for name, m in [("a=1..i=9 (biyectivo base9)", dict(zip('abcdefghi','123456789'))),
                    ("a=0..i=8 (base9)", dict(zip('abcdefghi','012345678'))),
                    ("a=1..i=9 (decimal)", dict(zip('abcdefghi','123456789')))]:
        digits = ''.join(m[c] for c in block)
        # base para interpretar
        bases = [9, 9, 10]
        b = bases[list(dict.fromkeys(['biy','b9','dec'])).index('')] if False else None
    # más claro: probar bases explícitas
    for mname, m in [("a=1..i=9", dict(zip('abcdefghi','123456789'))),
                     ("a=0..i=8", dict(zip('abcdefghi','012345678')))]:
        digits = ''.join(m[c] for c in block)
        for base in (9, 10):
            try:
                num = int(digits, base)
            except Exception:
                continue
            raw, ascii_h = num_to_text(num)
            pr = sum(1 for x in raw if 32<=x<127)/max(1,len(raw))
            if ascii_h and sum(1 for x in ascii_h if x.isprintable())/max(1,len(ascii_h)) > 0.7:
                print(f"  [{mname}, base {base}] hex->ascii: {ascii_h[:80]!r}")
            if pr > 0.75 and len(raw) >= 3:
                print(f"  [{mname}, base {base}] raw: {raw[:80]!r}  (pr={pr:.0%})")

show("dbbi", dbbi)
show("faed", faed)

# hipótesis: verificar si los bloques CONTIENEN las palabras objetivo (en algún encoding)
print("\n========== Verificación de hipótesis ==========")
for t in ["yellowblueprimes", "yinyang"]:
    print(f"  objetivo {t!r}: hex={t.encode().hex()}")
    # ¿el hex aparece como substring del big-int de dbbi/faed?
    for lbl, blk in [("dbbi", dbbi), ("faed", faed)]:
        for mname, m in [("a=1..9", dict(zip('abcdefghi','123456789'))), ("a=0..8", dict(zip('abcdefghi','012345678')))]:
            digits = ''.join(m[c] for c in blk)
            for base in (9,10):
                try:
                    hx = hex(int(digits, base))[2:]
                except Exception:
                    continue
                if t.encode().hex() in hx:
                    print(f"    🎯 '{t}' aparece en hex de {lbl} [{mname}, base {base}]")
