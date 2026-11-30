#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 161: C27 -> la clave es PERSONAL (amigos/familia la reconocen).
 Probar datos personales del registro publico del creador como passphrase.
"""
import base64, hashlib, os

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
def rt(b): return sum(1 for x in b if 32<=x<=126 or x in (10,13))/max(1,len(b))
hits=0
def try_pw(pw,label):
    global hits
    for md in ("md5","sha256"):
        k,iv=evp(pw,salt,md)
        try:
            d=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
            pt=d.update(ct)+d.finalize()
        except Exception: continue
        pad=pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad: pt=pt[:-pad]
        if len(pt)==64 and rt(pt)>0.85:
            print(f"\n🎉 HIT {label} [{md}] pw={pw!r}\n    {pt.decode('utf-8','replace')}")
            hits+=1

base=[
 # alias del creador
 "jrkbgrt","jrk","bgrt","jrkbgrts","JrkBgrt","jrk bgrt","gsmgjrk","jrkgsmg",
 # la pareja / better half
 "lucy","lucie","lucia","luce","Lucy","betterhalf","mybetterhalf","thebetterhalf",
 "halfandbetterhalf","halfandbette","mybetter","better","half","halfhalf",
 # vanity
 "17ucy1","17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa","1lucy","lucy17ucy1",
 # telegram / psicodelia
 "candyflipping","candyflip","purplepill","purple","lsd","lsd25","acid",
 "lucyinthesky","lucyintheskywithdiamonds","diamonds","white rabbit",
 "feed your head","feedurhead","whitebunny","konijn","konijnenhol",
 # nombres posibles
 "liam","1687liam","william","gabriel","raffael","raffaella","bella",
 "ciaobella","ciaobellao","theone","neo","salvation","salvatio","salvador",
]
cands=set()
for s in base:
    cands.add(s); cands.add(s.lower()); cands.add(s.upper()); cands.add(s.title())
    cands.add(hashlib.sha256(s.encode()).hexdigest())
    cands.add(hashlib.sha256(s.lower().encode()).hexdigest())
    cands.add(hashlib.sha256(hashlib.sha256(s.encode()).digest()).hexdigest())
print(f"candidatos personales: {len(cands)}")
for c in sorted(cands):
    try_pw(c, "salph")
print("HITS:", hits)
