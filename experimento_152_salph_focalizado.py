#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 152 (FOCALIZADO en salph_inner): contraseña del candado.
 Blob: Salted__ + sal 3ab585348552415d + 80 bytes ct.
 Derivacion exacta OpenSSL: EVP_BytesToKey (MD5 y SHA256) sobre el passphrase.
 Prueba: respuestas decodificadas, concatenaciones, anstoo (y derivados),
 valores numericos de anstoo, y sus sha256.
"""
import base64, hashlib, os, itertools

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
SALPH_B64="U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
salph=base64.b64decode(SALPH_B64)
salt=salph[8:16]; ct=salph[16:]
print(f"header={salph[:8]} salt={salt.hex()} ct={len(ct)} bytes (5 bloques -> 64B plano)")

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
def evp(pw, salt, md):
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
        if len(pt)==64 and ratio(pt)>0.8:
            return md,pt
    return None,None

# respuestas decodificadas + candidatos
base_words=["matrixsumlist","lastwordsbeforearchichoice","thispassword","enter",
            "theone","ciaobella","ciaobellao","anstoo","anstood","answerstoo",
            "answer","ans","ourfirsthintisyourlastcommand","salvation","salvatio",
            "salvador","savior","save","saved","redemption","yinyang","yingyang",
            "ying","yang","duality","balance","harmony","equilibrium","84",
            "11419201515","916431377","shabef","sha256","1141","cp1141"]
# concataciones en orden de la sopa
base_words += [
 "matrixsumlistlastwordsbeforearchichoicethispassword",
 "matrixsumlistlastwordsbeforearchichoicethispasswordenter",
 "matrixsumlistenterlastwordsbeforearchichoicethispassword",
 "matrixsumlistlastwordsbeforearchichoicethispasswordtheone",
 "matrixsumlistlastwordsbeforearchichoicethispasswordciaobella",
 "thispasswordenter",
 "entermatrixsumlist",
]

cands=set()
for w in base_words:
    cands.add(w); cands.add(w.lower()); cands.add(w.upper())
    cands.add(hashlib.sha256(w.encode()).hexdigest())
    cands.add(hashlib.sha256(hashlib.sha256(w.encode()).digest()).hexdigest())
# tambien sha256 de concat de pares/permutaciones de las 4 respuestas
for r in range(2,5):
    for perm in itertools.permutations(["matrixsumlist","lastwordsbeforearchichoice","thispassword","enter"],r):
        cands.add(hashlib.sha256("".join(perm).encode()).hexdigest())

print(f"candidatos: {len(cands)}")
hits=0
for c in sorted(cands):
    md,pt=try_pw(c)
    if pt:
        print(f"\n🎉🎉🎉 HIT passphrase={c!r} KDF={md}")
        print(f"    plaintext ({len(pt)} bytes): {pt!r}")
        print(f"    as text: {pt.decode('utf-8','replace')}")
        hits+=1
        break
print(f"\nHITS: {hits}")
if not hits:
    # mostrar algunos descifrados con mejor ratio (por si el umbral 0.8 es alto)
    print("\nmejores ratios (descifrados con mas imprimibles):")
    scored=[]
    for c in sorted(cands):
        for md in ("md5","sha256"):
            k,iv=evp(c,salt,md)
            try:
                d=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
                pt=d.update(ct)+d.finalize()
            except Exception: continue
            scored.append((ratio(pt), c, md, pt[:64]))
    scored.sort(reverse=True)
    for r,c,md,pt in scored[:8]:
        print(f"  {r:.2f} {md} {c[:30]!r} -> {pt[:40]!r}")
