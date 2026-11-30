#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 151: yinyang = 'duality' (CosmicDuality, en el titulo, a simple vista).
 Prueba como 4o ingrediente y como clave. Re-render del grafico inferior.
"""
import base64, hashlib, os, json, itertools
import numpy as np
from PIL import Image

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

yy=["duality","cosmicduality","cosmic","CosmicDuality","Duality","salphaseloncosmicduality",
    "salphaselon","cosmicdualityphase","theduality","dual","dualityof","yingyangduality",
    "cosmos","cosmicdualism","yinandyang","yin-yang","yinyang","yingyang"]
yb=["72331477179103127151167191","BYYYBBBYBBB"]
ml=["6108766549978798108108736759668","610876654997879"]
lw=["lastwordsbeforearchichoice","theone","ciaobella"]
print("=== yinyang = duality (titulo) ===")
n=0
for a,b_,c_,e in itertools.product(yb,ml,lw,yy):
    for sep in (""," "):
        for order in itertools.permutations([a,b_,c_,e]):
            concat=sep.join(order); n+=1
            dec(orc['cosmic'], hashlib.sha256(concat.encode()).hexdigest(), f"cosmic|{e}")
print(f"  {n} combinaciones cosmic")
for k,v in dict((y,y) for y in yy).items():
    for form in {v,v.lower(),hashlib.sha256(v.encode()).hexdigest()}:
        dec(orc['salph'],form,f"salph|{k}")
        dec(orc['p32'],form,f"p32|{k}")
print("HITS:",hits)

# ---- re-render del grafico inferior (buscar yin-yang) ----
print("\n=== grafico bajo la linea roja (re-render) ===")
img=np.array(Image.open(os.path.join(BASE_DIR,"gsmg_repo","puzzle.png")).convert("RGB"))
r,g,b=img[...,0].astype(int),img[...,1].astype(int),img[...,2].astype(int)
rojo=(r>150)&(g<90)&(b<90); fr=np.where(rojo.mean(axis=1)>0.5)[0]
low=img[(fr.max()+1):]
g2=low.mean(axis=2)
K=3
small=(g2[:len(g2)//K*K,:low.shape[1]//K*K].reshape(len(g2)//K,K,low.shape[1]//K,K).mean(axis=(1,3))<128)
# grafico = banda superior (y 0..62 en small)
eye=small[:62]
# recortar al contenido
cols=np.where(eye.sum(axis=0)>0)[0]; rows=np.where(eye.sum(axis=1)>0)[0]
e=eye[rows.min():rows.max()+1, cols.min():cols.max()+1]
print(f"grafico {e.shape[1]}x{e.shape[0]}")
for row in e[::2]:
    print(''.join('##' if v else '..' for v in row[::2]))
