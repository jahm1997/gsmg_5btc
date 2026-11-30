#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 150: aplicar a dbbi y faed el METODO EXACTO del README:
 letters a..i -> 1..9 -> numero decimal -> base16 -> hex -> ascii.
"""
import json, os

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi=d["dbbi"]; faed=d["faed"]

M=str.maketrans("abcdefghi","123456789")
for name,s in (("dbbi",dbbi),("faed",faed)):
    digits=s.translate(M)
    print(f"\n=== {name} ({len(s)} letras -> {len(digits)} digitos) ===")
    print(f"  digitos: {digits[:80]}...")
    # metodo: decimal -> hex -> bytes
    try:
        n=int(digits,10)
        hx=hex(n)[2:]
        if len(hx)%2: hx='0'+hx
        b=bytes.fromhex(hx)
        pr=sum(1 for x in b if 32<=x<127)/max(1,len(b))
        print(f"  hex len: {len(hx)} -> {len(b)} bytes")
        print(f"  printable {pr:.0%}")
        print(f"  ascii: {b[:200]!r}")
    except Exception as e:
        print("  error:",e)
