#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 97: barrido de alineacion y variantes de mascara sobre tail_digits.
- decode completo de los 104 digitos (sin mascara)
- sel_a / sel_b con desplazamiento de alineacion (-3..+3 digitos)
- mascara abba1 invertida y revertida
- puntuacion por palabras inglesas
- los que puntuen, se prueban contra los 3 oraculos
"""
import hashlib, base64, os, json, itertools

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

inv = {'F':'0','U':'2','B':'3','C':'5','D':'6','O':'7','R':'8','A':'9',
       'L':'11','E':'12','T':'13','H':'14','I':'15','N':'16','G':'17','K':'18','Y':'19',
       'M':'40','V':'41','P':'42','S':'43','J':'45','Q':'46','Z':'47','X':'48','W':'49'}
tab = {'0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A','10':'.',
       '11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
       '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W'}

def decode_vic(d):
    out=[]; i=0
    while i < len(d):
        c = d[i]
        if c in ('1','4') and i+1 < len(d):
            out.append(tab.get(d[i:i+2],'?')); i+=2
        else:
            out.append(tab.get(c,'?')); i+=1
    return ''.join(out)

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga".upper()
tail_digits = "".join(inv.get(c,'') for c in tail_64)
abba1 = json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))["abba1"]

WORDS = ["THE","YOU","WON","RABBIT","RAB","YIN","YANG","HALF","BETTER","ONE",
         "KEY","AND","FOR","NOT","ALL","ARE","WITH","THIS","THAT","FIND","LOOK",
         "SALVATION","LOVE","LUCY","GSMG","BUILD","HELP","SEED","PLANTED"]

def score(t):
    s = 0; found=[]
    for w in WORDS:
        if w in t: s += 1; found.append(w)
    return s, found

results = []
def add(label, text):
    sc, words = score(text)
    results.append((sc, label, text, words))

# 1. decode completo de los 104 digitos
add("full_104", decode_vic(tail_digits))

# 2. mascaras y alineaciones
masks = {
    "abba1_ab": abba1,
    "abba1_rev": abba1[::-1],
    "abba1_ab_inv": ''.join('b' if c=='a' else 'a' for c in abba1),
}
for mname, mask in masks.items():
    for pick in ('a','b'):
        digits = "".join(tail_digits[i] for i,c in enumerate(mask) if c==pick)
        # alineacion: quitar 0..3 digitos del inicio, o añadir 0..3 digitos 0..9
        for cut in range(0,4):
            add(f"{mname}:{pick}:cut{cut}", decode_vic(digits[cut:]))
        for pre in range(0,10):
            add(f"{mname}:{pick}:pre{pre}", decode_vic(str(pre)+digits))

# 3. ordenar por score
results.sort(key=lambda x: (-x[0], len(x[2])))
print(f"Variantes: {len(results)}\n")
seen=set()
top=[]
for sc,label,text,words in results:
    if text in seen: continue
    seen.add(text)
    if sc >= 2:
        top.append((sc,label,text,words))
        print(f"[{sc}] {label:24} {words}  ->  {text[:80]}")

if not top:
    print("Sin variantes con >=2 palabras inglesas. Mejores 10 por score:")
    for sc,label,text,words in results[:10]:
        print(f"[{sc}] {label:24} -> {text[:80]}")

# 4. probar contra oraculos los mejores
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

def load_o(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: d=f.read().strip()
    if d.startswith(b"Salted__"): return d
    try:
        x=base64.b64decode(d)
        if x.startswith(b"Salted__"): return x
    except Exception: pass
    return d

oracles = {"salph":load_o("ct_salphaseion.txt"),"p32":load_o("ct_p32_trailing.txt"),
           "cosmic":load_o("ct_cosmic.txt")}

def evp(pw,salt,md):
    dg = hashlib.md5 if md=="md5" else hashlib.sha256
    dtmp=b""; kiv=b""
    while len(kiv)<48:
        h=dg()
        if dtmp: h.update(dtmp)
        h.update(pw); h.update(salt); dtmp=h.digest(); kiv+=dtmp
    return kiv[:32],kiv[32:48]

def ratio(b): return sum(1 for x in b if 32<=x<=126 or x in (10,13))/max(1,len(b))

hits=0
tested=set()
for sc,label,text,words in results:
    if text in tested: continue
    tested.add(text)
    for v in (text, text.lower(), ''.join(c for c in text if c.isalpha())):
        for oracle,oname in oracles.items():
            salt=oracle[8:16]; ct=oracle[16:]
            for md in ("md5","sha256"):
                key,iv=evp(v.encode(),salt,md)
                try:
                    dec=Cipher(algorithms.AES(key),modes.CBC(iv),backend=default_backend()).decryptor()
                    pt=dec.update(ct)+dec.finalize()
                except Exception: continue
                pad=pt[-1]
                if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
                if len(pt)>8 and ratio(pt)>0.85:
                    print(f"\n*** HIT {oname} [{label}] [{md}] {pt[:200]!r}")
                    hits+=1
  
print(f"\nTOTAL HITS: {hits}  | variantes probadas: {len(tested)}")
