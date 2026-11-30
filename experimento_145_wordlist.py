#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 145 (terreno nuevo 1): wordlist EXHAUSTIVA desde los textos
descifrados de fases 1-3.2 + README. Cada palabra y frase (y sus hashes)
como contraseña de salph_inner / p32 / cosmic.
Tambien las sales como datos.
"""
import base64, hashlib, os, re, json

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def aes_dec_bytes(blob, pw):
    if not blob.startswith(b"Salted__"):
        try: blob=base64.b64decode(blob)
        except Exception: return b""
    salt=blob[8:16]; ct=blob[16:]
    for md in ("md5","sha256"):
        dg=hashlib.md5 if md=="md5" else hashlib.sha256
        dt=b"";kv=b""
        while len(kv)<48:
            h=dg()
            if dt: h.update(dt)
            h.update(pw.encode());h.update(salt);dt=h.digest();kv+=dt
        k,iv=kv[:32],kv[32:48]
        try:
            from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
            from cryptography.hazmat.backends import default_backend
            d=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            p=d.update(ct)+d.finalize()
        except Exception: continue
        pad=p[-1]
        if 1<=pad<=16 and p[-pad:]==bytes([pad])*pad: p=p[:-pad]
        if sum(1 for x in p if 32<=x<127)/max(1,len(p))>0.3: return p
    return b""

# ---- textos fuente ----
sources=[]
PW={"ct_phase2.txt":"eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf",
     "ct_phase3.txt":"1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
     "ct_phase32.txt":"250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"}
for fn,pw in PW.items():
    p=aes_dec_bytes(open(os.path.join(BASE_DIR,fn),"rb").read(),pw)
    sources.append(p.decode("latin1"))
# README y docs .md
for f in os.listdir(BASE_DIR):
    if f.endswith(".md"):
        sources.append(open(os.path.join(BASE_DIR,f),encoding="utf-8",errors="ignore").read())
blob=open(os.path.join(BASE_DIR,"gsmg_repo","README.md"),encoding="utf-8",errors="ignore").read()
sources.append(blob)

# ---- construir wordlist ----
words=set()
texts=" ".join(sources)
for w in re.findall(r"[A-Za-z]{3,}", texts):
    words.add(w.lower())
# frases de 2-4 palabras
phrases=set()
for m in re.findall(r"[A-Za-z]+(?: [A-Za-z]+){1,4}", texts):
    p_=m.lower().strip()
    if 5<=len(p_)<=60: phrases.add(p_)
# frases sin espacios
for p in list(phrases):
    phrases.add(p.replace(" ",""))

# conocidas importantes
KNOWN=["theflowerblossomsthroughwhatseemstobeaconcretesurface","causality",
       "safenet","luna","hsm","11110","giveit","justonesecond",
       "jacquefresco","heisenbergsuncertaintyprinciple","theone","ciaobella",
       "matrixsumlist","lastwordsbeforearchichoice","thispassword","enter",
       "anstoo","ourfirsthintisyourlastcommand","salvation","salvatio","liam",
       "1687liam","yinyang","yingyang","globallysupportingmygeneration",
       "globallysupportingmygenerationio","gsmgio","5btc"]
for k in KNOWN: words.add(k.lower())

print(f"words: {len(words)}  frases: {len(phrases)}")

# ---- oraculos ----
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
            print(f"\n*** HIT {label} [{md}] pw={pw!r}\n    {pt[:200]!r}")
            hits+=1

cands=set(words)|set(phrases)
print(f"candidatos totales: {len(cands)}")
n=0
for c in cands:
    for form in {c, c.lower(), c.upper(), hashlib.sha256(c.encode()).hexdigest(),
                 hashlib.sha256(hashlib.sha256(c.encode()).digest()).hexdigest()}:
        n+=1
        for oname,o in orc.items():
            dec(o,form,f"{oname}|{c[:24]}")
print(f"probadas {n} x 3 oraculos")

# ---- sales como datos ----
print("\n=== sales ===")
for fn in ("ct_salphaseion.txt","ct_p32_trailing.txt","ct_cosmic.txt"):
    o=load_o(fn); salt=o[8:16]
    print(f"  {fn}: salt={salt.hex()}  ascii={salt!r}  rev={salt[::-1].hex()}")
    # sal como password
    for pw in (salt.hex(), salt[::-1].hex(), str(int(salt.hex(),16)), salt.decode('latin1')):
        dec(orc['salph'],pw,f"salph|salt-{fn}")
        dec(orc['p32'],pw,f"p32|salt-{fn}")
print("HITS:",hits)
