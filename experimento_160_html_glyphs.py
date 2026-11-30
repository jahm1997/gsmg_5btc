#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 160: candidatos del gsmg_home.html que NUNCA se probaron.
 - 'GSMG.IO5BTCPUZZLECHALLENGE' (con .IO, distinto al README sin punto)
 - la cadena de glifos '0101...01' + titulo
 - '0101' como bytes (0x55 = 'U') y como binario 5
 - numeros: 7 shards, 12 fractures, 80 frames, 84, 9 años, 2017-2026
"""
import base64, hashlib, os, itertools

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
SALPH="U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
blob=base64.b64decode(SALPH)
from gsmg_oracle import evaluar_candidato_aes
hits=0
def try_pw(pw,label):
    global hits
    pw_b = pw.encode() if isinstance(pw, str) else pw
    for md in ("md5","sha256"):
        res = evaluar_candidato_aes(blob, pw_b, md=md)
        if res and res.get("valido"):
            print(f"\n🎉 HIT (gsmg_oracle) {label} [{md}] pw={pw!r}\n    {res}")
            hits+=1

ADDR="1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
T1="GSMG.IO5BTCPUZZLECHALLENGE"          # con .IO
T2="GSMGIO5BTCPUZZLECHALLENGE"           # sin punto (el README)
glyphs="01010101010101010101010101010101010101010101010101010101"
base=[]
base += [T1, T2, T1+ADDR, T2+ADDR, glyphs, glyphs+T1, glyphs+ADDR, glyphs+T1+ADDR]
base += ["01010101","0101","0x55","55","85","U","UU","55555555","5"]
base += ["SYSTEMFAILURE","SYSTEM FAILURE","systemfailure","thelightsareoff","Thelightsareoff",
        "nineteenyears","nineyearsofchaos","oneyearyears","onemysteryremains",
        "20172026","2017-2026","2017","2026","9","7","12","80","84","71280","7 12 80"]
# '0101' repetido como bytes 0x55
for n in (7,12,29,40,56,58,64,80):
    base.append(chr(0x55)*n)
    base.append("01"*n)
    base.append("5"*n)

cands=set()
for s in base:
    cands.add(s); cands.add(s.lower()); cands.add(s.upper())
    cands.add(hashlib.sha256(s.encode()).hexdigest())
    cands.add(hashlib.sha256(hashlib.sha256(s.encode()).digest()).hexdigest())

print(f"candidatos: {len(cands)}")
for c in sorted(cands):
    try_pw(c, "salph")
print("HITS:", hits)
