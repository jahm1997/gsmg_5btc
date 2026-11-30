#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 104: el OJO del conejo (#FEFEFE) selecciona 6 letras de faed (95x6).
Candidatos yinyang: iicecb, egdebh, eieeec, eifgbf (+ digitos, + hex, + variantes)
Se prueban como 4o ingrediente de cosmic (con todas las variantes de los otros 3)
y como clave directa de los 3 oraculos.
Ademas: patron de orejas 101010/42 como zero-out y semilla.
"""
import hashlib, base64, os, json, itertools

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d = json.load(open(os.path.join(BASE_DIR,"bloques_salphaseion.json")))
abba1, dbbi, faed = d["abba1"], d["dbbi"], d["faed"]

def load_o(fn):
    with open(os.path.join(BASE_DIR,fn),"rb") as f: x=f.read().strip()
    if x.startswith(b"Salted__"): return x
    try:
        y=base64.b64decode(x)
        if y.startswith(b"Salted__"): return y
    except Exception: pass
    return x

oracles={n:load_o(f) for n,f in [("salph","ct_salphaseion.txt"),
                                 ("p32","ct_p32_trailing.txt"),
                                 ("cosmic","ct_cosmic.txt")]}

def evp(pw,salt,md="md5"):
    if isinstance(pw,str): pw=pw.encode()
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dtmp=b""; kiv=b""
    while len(kiv)<48:
        h=dg()
        if dtmp: h.update(dtmp)
        h.update(pw); h.update(salt); dtmp=h.digest(); kiv+=dtmp
    return kiv[:32],kiv[32:48]

def ratio(b): return sum(1 for c in b if 32<=c<=126 or c in (10,13))/max(1,len(b))
HITS=[]
def try_dec(oracle, pw, label):
    salt=oracle[8:16]; ct=oracle[16:]
    for md in ("md5","sha256"):
        key,iv=evp(pw,salt,md)
        try:
            from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
            from cryptography.hazmat.backends import default_backend
            dec=Cipher(algorithms.AES(key),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=dec.update(ct)+dec.finalize()
        except Exception: continue
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)>8 and ratio(pt)>0.85:
            msg=f"*** HIT {label} [{md}] {pt[:200]!r}"
            print(msg); HITS.append(msg); return True
    return False

# ---------- los 6 caracteres de faed en el ojo #FEFEFE ----------
eye = {
 "row_major":   "iicecb",
 "col_major":   "egdebh",
 "spiral_p0":   "eieeec",
 "ulam":        "eifgbf",
}
def dig(s): return ''.join(str('abcdefghi'.index(c)+1) for c in s)  # a=1..i=9

yy = {}
for k,v in eye.items():
    yy[f"eye_{k}"] = v
    yy[f"eye_{k}_upper"] = v.upper()
    yy[f"eye_{k}_digits"] = dig(v)
    yy[f"eye_{k}_rev"] = v[::-1]
    yy[f"eye_{k}_hex"] = dig(v)  # digitos = valor
yy["eye_prompt"] = "".join(v for v in eye.values())   # los 4 juntos
yy["eye_prompt2"] = "".join(eye[k] for k in ("row_major","col_major","spiral_p0","ulam"))

# patron orejas 101010 / 42
yy["ears_101010"]="101010"; yy["ears_42"]="42"; yy["ears_fefefe"]="fefefe"
yy["ears_tooth"]="iicecb"+"101010"

print("=== candidatos yinyang (ojo del conejo) ===")
for k,v in yy.items(): print(f"  {k:22} = {v}")

# ---------- 1) como 4o ingrediente de cosmic ----------
yb=["72331477179103127151167191","BYYYBBBYBBB","0x776","23571113171923"]
ml=["6108766549978798108108736759668","610876654997879","8108108736759668"]
lw=["lastwordsbeforearchichoice","theone","ciaobella"]
seps=[""," ",".","-"]
n=0
print("\n=== 4o ingrediente en cosmic ===")
for a,b,c,e in itertools.product(yb,ml,lw,yy.values()):
    for sep in seps:
        concat=f"{a}{sep}{b}{sep}{c}{sep}{e}"
        n+=1
        if try_dec(oracles["cosmic"], concat, f"cosmic|{e[:14]}"): pass
        elif try_dec(oracles["cosmic"], hashlib.sha256(concat.encode()).hexdigest(), f"cosmic-sha256|{e[:14]}"): pass
print(f"  probadas {n} combinaciones (x2 hashes)")

# ---------- 2) como clave directa de los 3 oraculos ----------
print("\n=== clave directa de los 3 oraculos ===")
m=0
for k,v in yy.items():
    for form in {v, v.lower(), v.upper(),
                 hashlib.sha256(v.encode()).hexdigest(),
                 hashlib.sha256(hashlib.sha256(v.encode()).digest()).hexdigest()}:
        for oname,oracle in oracles.items():
            m+=1
            try_dec(oracle, form, f"{oname}|{k}")
print(f"  probadas {m} formas")
print(f"\nTOTAL HITS: {len(HITS)}")
