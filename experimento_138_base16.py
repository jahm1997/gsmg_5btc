#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 138: aplicar al bloque el METODO DOCUMENTADO del autor
(a1z26 -> base 16 -> hex -> ascii), con varios mapeos simbolo->letra.
"""
import base64, hashlib, os, itertools
from collections import Counter
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
PW="250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
blob=base64.b64decode(open(os.path.join(BASE_DIR,"ct_phase32.txt"),"rb").read().strip())
salt=blob[8:16]; ct=blob[16:]
def evp(pw,salt,md):
    pw=pw.encode(); dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dt=b"";kv=b""
    while len(kv)<48:
        h=dg()
        if dt: h.update(dt)
        h.update(pw);h.update(salt);dt=h.digest();kv+=dt
    return kv[:32],kv[32:48]
pt=None
for md in ("md5","sha256"):
    k,iv=evp(PW,salt,md)
    d=Cipher(algorithms.AES(k),modes.CBC(iv),backend=default_backend()).decryptor()
    p=d.update(ct)+d.finalize(); pad=p[-1]
    if 1<=pad<=16 and p[-pad:]==bytes([pad])*pad: p=p[:-pad]
    if b"One for one" in p: pt=p;break
hi=[i for i,b in enumerate(pt) if b>127]
block=pt[hi[0]:hi[-1]+1]
cnt=Counter(block)
print(f"bloque {len(block)} chars, {len(cnt)} simbolos")

orders={
 "freq": [b for b,_ in cnt.most_common()],
 "byte": sorted(cnt),
 "byte_rev": sorted(cnt,reverse=True),
 "freq_rev": [b for b,_ in cnt.most_common()][::-1],
}
# mapeo simbolo -> numero 1..26 segun su posicion en la orden
def to_digits(order):
    mp={s:i+1 for i,s in enumerate(order)}
    return ''.join(str(mp[b]) for b in block)

def try_hex(s, label):
    # 1) int(s,16) -> bytes
    try:
        n=int(s,16)
        b=n.to_bytes((n.bit_length()+7)//8,'big')
        pr=sum(1 for x in b if 32<=x<127 or x in (10,13))/max(1,len(b))
        if pr>0.85:
            print(f"  [{label}] HEX->ASCII ({pr:.0%}): {b[:150]!r}")
            return b
    except Exception:
        pass
    # 2) base16 -> cada par como hex
    try:
        pairs=[s[i:i+2] for i in range(0,len(s)-1,2)]
        b=bytes(int(p,16) for p in pairs)
        pr=sum(1 for x in b if 32<=x<127 or x in (10,13))/max(1,len(b))
        if pr>0.85:
            print(f"  [{label}] pares->ASCII ({pr:.0%}): {b[:150]!r}")
            return b
    except Exception:
        pass
    return None

print("\n=== a1z26 -> base16 -> hex -> ascii ===")
found=[]
for oname,order in orders.items():
    d=to_digits(order)
    print(f"\n-- orden {oname}: {d[:60]}...")
    r=try_hex(d, oname)
    if r: found.append((oname,r))
    # tambien con desplazamientos mod (por si el mapeo es 0..25)
    d0=''.join(str((int(c)-1)) for c in d)
    try_hex(d0, oname+"_0based")

# tambien: el metodo del README sobre los segmentos -> aplicar al bloque con
# la MISMA convencion: quitar ceros? probar base16 con relleno
print("\n=== variantes: base16 con 'o'->0 (si hubiera o) ===")
if b'o' in block or True:
    pass

print("\n=== resultados ===")
print("encontrados:",len(found))
