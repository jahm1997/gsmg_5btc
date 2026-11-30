#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 126: el bloque MOJIBAKE del plaintext de la fase 3.2.
Descifra ct_phase32.txt con la password documentada y examina los BYTES reales.
Prueba cp437, cp850, utf-16, latin1, etc.
"""
import base64, hashlib, os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
PW="250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"

raw=open(os.path.join(BASE_DIR,"ct_phase32.txt"),"rb").read()
raw=raw.strip()
try:
    blob=base64.b64decode(raw)
except Exception:
    blob=raw
print("blob:",len(blob),"salted:",blob.startswith(b"Salted__"))
salt=blob[8:16]; ct=blob[16:]

def evp(pw,salt,klen=32,ivlen=16,md="md5"):
    pw=pw.encode() if isinstance(pw,str) else pw
    dg=hashlib.md5 if md=="md5" else hashlib.sha256
    dt=b"";kv=b""
    while len(kv)<klen+ivlen:
        h=dg()
        if dt: h.update(dt)
        h.update(pw);h.update(salt);dt=h.digest();kv+=dt
    return kv[:klen],kv[klen:klen+ivlen]

pt=None
for md in ("md5","sha256"):
    key,iv=evp(PW,salt,32,16,md)
    d=Cipher(algorithms.AES(key),modes.CBC(iv),backend=default_backend()).decryptor()
    p=d.update(ct)+d.finalize()
    pad=p[-1]
    if 1<=pad<=16 and p[-pad:]==bytes([pad])*pad: p=p[:-pad]
    if b"I've been waiting" in p or b"Wake up" in p:
        pt=p; print(f"descifrado OK con KDF {md}, {len(p)} bytes"); break

if pt is None:
    print("no se pudo descifrar"); raise SystemExit

print("\n--- primeros 120 bytes en hex ---")
print(pt[:120].hex())
print("\n--- como latin1 (crudo) ---")
print(repr(pt[:150]))

# encontrar el bloque "raro": bytes > 127
hi=[i for i,b in enumerate(pt) if b>127]
print(f"\nbytes >127: {len(hi)}  primer indice={hi[0] if hi else None} ultimo={hi[-1] if hi else None}")
if hi:
    start=max(0,hi[0]-40); end=min(len(pt),hi[-1]+40)
    block=pt[start:end]
    print(f"\n--- bloque (bytes {start}..{end}) ---")
    print(repr(block[:200]))
    print("\n--- hex del bloque ---")
    print(block[:200].hex())
    # probar codificaciones
    for enc in ("cp437","cp850","cp866","latin1","utf-8","utf-16-le","utf-16-be","cp1252","koi8-r"):
        try:
            s=block.decode(enc)
            printable=sum(1 for c in s if c.isprintable() or c in '\n\r\t')/max(1,len(s))
            if printable>0.9:
                print(f"\n[{enc}] {printable:.0%} imprimible:")
                print(s[:400])
        except Exception as e:
            pass
