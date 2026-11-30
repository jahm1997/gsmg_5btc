#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 154: decodificar dbbi y faed con el CHECKERBOARD VIC de fase 3.2
 (straddles 1 y 4, alfabeto FUBCDORA.LETHINGKYMVPS.JQZXW).
 dbbi/faed son solo a..i (digitos 1-9) -> es el rango exacto del VIC.
"""
import json, os

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d=json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
dbbi=d["dbbi"]; faed=d["faed"]
M=str.maketrans("abcdefghi","123456789")
ddbbi=dbbi.translate(M); dfaed=faed.translate(M)

# tabla VIC fase 3.2 (straddles 1 y 4)
table = {
 '0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A',
 '10':'.','11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
 '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W',
}
def decode_vic(dstr, straddles):
    out=[]; i=0
    while i<len(dstr):
        c=dstr[i]
        if c in straddles and i+1<len(dstr):
            out.append(table.get(dstr[i:i+2],'?')); i+=2
        else:
            out.append(table.get(c,'?')); i+=1
    return ''.join(out)

for name,dig in (("dbbi",ddbbi),("faed",dfaed)):
    print(f"\n=== {name} ({len(dig)} digitos) ===")
    for straddles in (("1","4"),("2","3"),("1","3"),("2","4"),("3","4"),
                      ("1","2"),("4","7"),("5","7"),("2","3","5","7")):
        out=decode_vic(dig, straddles)
        # contar '?' y mostrar
        q=out.count('?')
        print(f"  straddles {straddles}: {out[:60]}  (?={q})")
