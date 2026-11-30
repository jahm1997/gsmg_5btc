#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probar TODOS los cifrados OpenSSL + TODOS los KDF sobre salph_inner.
(El header 'Salted__' aplica a aes/des3/bf/cast/rc4, no solo AES.)"""
import base64, hashlib, itertools
from Crypto.Cipher import AES, DES3, DES, Blowfish, CAST, ARC4
from Crypto.Util.Padding import unpad

SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")
salt = SALPH[8:16]; ct = SALPH[16:]

def ratio(b):
    return sum(1 for x in b if 32<=x<127)/max(1,len(b))

def evp(pw, salt, md, key_len, iv_len):
    out=b""; d=b""
    while len(out)<key_len+iv_len:
        d=hashlib.new(md, d+pw+salt).digest(); out+=d
    return out[:key_len], out[key_len:key_len+iv_len]

# passphrases (top candidates)
pws = [
    "thispassword","enter","enterthispassword","thispasswordenter",
    "matrixsumlist","lastwordsbeforearchichoice",
    "matrixsumlistenterlastwordsbeforearchichoicethispassword",
    "sha256","anstoo","santo","santa","sanctus","salvation","saint","savior",
    "theone","causality","neo","matrix","oracle","architect",
    "yellowblueprimes","yinyang","yingyang","ying yang","yin yang","lucy","Lucy",
    "gsmg","globallysupportingmygeneration","helpusbuildit",
    "purple","purplepill","candyflipping","lsd","whiterabbit","alice",
    "ourfirsthintisyourlastcommand","yourlastcommand","firsthint","lastcommand",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "BYYYBBBYBBB","72331477179103127151167191","233147127","77179103151167191",
    "610876654997879","8108108736759668","58765643787767","78597535657667",
    "64","8","7","87","128","104","101010","42","127","86","8686",
]
# añadir sha256 de cada una
pws = list(dict.fromkeys(pws + [hashlib.sha256(p.encode()).hexdigest() for p in pws]))

hits = 0
def try_cipher(pw, md, name):
    global hits
    candidates = []
    # AES
    for kl in (16,24,32):
        for mode in (AES.MODE_CBC, AES.MODE_ECB):
            ivl = 16 if mode==AES.MODE_CBC else 0
            k = evp(pw, salt, md, kl, ivl)[0]
            iv = evp(pw, salt, md, kl, ivl)[1] if ivl else None
            try:
                c = AES.new(k, mode, iv) if iv is not None else AES.new(k, mode)
                candidates.append(("AES-"+str(kl*8), c.decrypt(ct)))
            except Exception: pass
    # 3DES (key 24)
    k,iv = evp(pw, salt, md, 24, 8)
    try: candidates.append(("3DES-CBC", DES3.new(k, DES3.MODE_CBC, iv).decrypt(ct)))
    except Exception: pass
    try: candidates.append(("3DES-ECB", DES3.new(k, DES3.MODE_ECB).decrypt(ct)))
    except Exception: pass
    # Blowfish
    k,iv = evp(pw, salt, md, 16, 8)
    try: candidates.append(("Blowfish-CBC", Blowfish.new(k, Blowfish.MODE_CBC, iv).decrypt(ct)))
    except Exception: pass
    try: candidates.append(("Blowfish-ECB", Blowfish.new(k, Blowfish.MODE_ECB).decrypt(ct)))
    except Exception: pass
    # CAST5
    try: candidates.append(("CAST5-CBC", CAST.new(k, CAST.MODE_CBC, iv).decrypt(ct)))
    except Exception: pass
    # RC4
    k = evp(pw, salt, md, 16, 0)[0]
    try: candidates.append(("RC4", ARC4.new(k).decrypt(ct)))
    except Exception: pass

    for cname, pt in candidates:
        pad = pt[-1]
        if 1<=pad<=16 and pt[-pad:]==bytes([pad])*pad:
            pt2 = pt[:-pad]
        else:
            pt2 = pt
        if len(pt2)>8 and ratio(pt2)>0.8:
            print(f"\n★★★ ¡ABIERTO! [{cname} md={md} pw={name}]")
            print(pt2.decode('utf-8','replace'))
            hits += 1; return True
    return False

print(f"Probando {len(pws)} passphrases × {4} KDF × {10} cifrados...")
for pw in pws:
    for md in ('md5','sha1','sha256','sha512'):
        if try_cipher(pw.encode(), md, pw[:30]):
            raise SystemExit

print(f"\nTotal aberturas: {hits}")
if hits==0:
    print("Sin éxito en ningún cifrado/KDF.")
