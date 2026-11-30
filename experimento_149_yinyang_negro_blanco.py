#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 149: yinyang = NEGRO + BLANCO (las sumas del tablero).
 Hipotesis: 'a simple vista pero escondido' = el yin-yang es el equilibrio
 86/86 del tablero, ya cuantificado como listas de sumas negras y blancas.
 Prueba exhaustiva como 4o ingrediente (y como clave), con todos los ordenes
 y separadores.
"""
import base64, hashlib, os, json, itertools

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_o(fn):
    x=open(os.path.join(BASE_DIR,fn),"rb").read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x
orc={'salph':load_o("ct_salphaseion.txt"),'p32':load_o("ct_p32_trailing.txt"),'cosmic':load_o("ct_cosmic.txt")}
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
def evp(pw,salt,md):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dt=b"";kv=b""
    while len(kv)<48:
        h=dg()
        if dt: h.update(dt)
        h.update(pw);h.update(salt);dt=h.digest();kv+=dt
    return kv[:32],kv[32:48]
def ratio(b): return sum(1 for x in b if 32<=x<=126 or x in (10,13))/max(1,len(b))
hits=0
def dec(o,pw,label):
    global hits
    salt=o[8:16]; ct=o[16:]
    for md in ("md5","sha256"):
        k,iv=evp(pw,salt,md)
        try:
            dd=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=dd.update(ct)+dd.finalize()
        except Exception: continue
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>8 and ratio(pt)>0.85:
            print(f"\n*** HIT {label} [{md}]\n    {pt[:250]!r}")
            hits+=1

BR="58765643787767"; BC="78597535657667"
WR="74677689546665"; WC="64646797774775"
black=BR+BC; white=WR+WC

yy = {
 "negro": black,
 "blanco": white,
 "negro_blanco": black+white,
 "blanco_negro": white+black,
 "negro_filas": BR, "negro_cols": BC,
 "blanco_filas": WR, "blanco_cols": WC,
 "86": "86", "8686": "8686", "172": "172",
 "negro_86": BR+BC+"86", "86_negro": "86"+BR+BC,
 "blackwhite": "blackwhite", "yinandyang": "yinandyang",
 "suma_negro": str(sum(int(c) for c in black)),
 "suma_blanco": str(sum(int(c) for c in white)),
}

yb=["72331477179103127151167191","BYYYBBBYBBB","233147127","77179103151167191"]
ml=["6108766549978798108108736759668","610876654997879","8108108736759668"]
lw=["lastwordsbeforearchichoice","theone","ciaobella"]

# 1) como 4o ingrediente (con todas las variantes de los otros 3)
print("=== yinyang = negro+blanco como 4o ingrediente ===")
n=0
for a,b_,c_,e in itertools.product(yb,ml,lw,yy.values()):
    for sep in (""," ",".", "-"):
        for order in itertools.permutations([a,b_,c_,e]):
            concat=sep.join(order); n+=1
            dec(orc['cosmic'], hashlib.sha256(concat.encode()).hexdigest(), f"cosmic|{e[:16]}")
print(f"  probadas {n} combinaciones de cosmic")

# 2) como clave directa de los 3 candados
print("\n=== yinyang como clave directa ===")
m=0
for k,v in yy.items():
    for form in {v, v.lower(), hashlib.sha256(v.encode()).hexdigest()}:
        m+=1
        dec(orc['salph'],form,f"salph|{k}")
        dec(orc['p32'],form,f"p32|{k}")
        dec(orc['cosmic'],form,f"cosmic|{k}")
print(f"  probadas {m} formas x 3 candados")
print("\nHITS:",hits)
