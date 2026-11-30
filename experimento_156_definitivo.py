#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 156 (DEFINITIVO para salph_inner): password = sha256(respuestas).
 Cubre TODOS los valores/labels, TODOS los ordenes, separadores adicionales,
 y los valores numericos. KDF md5+sha256.
"""
import base64, hashlib, itertools, os

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
SALPH="U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
blob=base64.b64decode(SALPH); salt=blob[8:16]; ct=blob[16:]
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
def try_pw(pw):
    for md in ("md5","sha256"):
        k,iv=evp(pw,salt,md)
        try:
            d=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=d.update(ct)+d.finalize()
        except Exception: continue
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)==64 and ratio(pt)>0.85: return md,pt
    return None,None

# respuestas: labels y valores
parts={
 "m_label":"matrixsumlist",
 "m_rows":"610876654997879",
 "m_cols":"8108108736759668",
 "m_full":"6108766549978798108108736759668",
 "lw_label":"lastwordsbeforearchichoice",
 "lw_theone":"theone",
 "lw_ciao":"ciaobella",
 "lw_ciaoo":"ciaobellao",
 "pw":"thispassword",
 "enter":"enter",
 "anstoo":"anstoo",
 "ans_too":"answerstoo",
 "yb":"72331477179103127151167191",
 "shabef":"shabef",
}
# combinar en "frases" candidatas de 1..5 partes, con separadores
seps=[""," ",".", "-","_","|",":","·",""," "]
seen=set(); cands=set()
keys=list(parts.keys())
for r in range(1,6):
    for combo in itertools.permutations(keys,r):
        vals=[parts[k] for k in combo]
        for sep in seps:
            s=sep.join(vals)
            if s not in seen:
                seen.add(s)
                cands.add(s)
                cands.add(s.lower())
                cands.add(s.upper())
# sha256 y doble-sha256 de todo
hashed=set()
for c in list(cands):
    hashed.add(hashlib.sha256(c.encode()).hexdigest())
    hashed.add(hashlib.sha256(hashlib.sha256(c.encode()).digest()).hexdigest())
    # tambien sha256 de la version sin separadores
    noc=c.replace(" ","").replace(".","").replace("-","").replace("_","").replace("|","").replace(":","").replace("·","")
    hashed.add(hashlib.sha256(noc.encode()).hexdigest())

allpw=set(cands)|hashed
print(f"total candidatos de passphrase: {len(allpw)}")
hits=0
for pw in allpw:
    md,pt=try_pw(pw)
    if pt:
        print(f"\n🎉🎉🎉 HIT pw={pw!r} KDF={md}")
        print(f"    64B plaintext: {pt!r}")
        print(f"    texto: {pt.decode('utf-8','replace')}")
        hits+=1; break
print(f"\nHITS: {hits}")
