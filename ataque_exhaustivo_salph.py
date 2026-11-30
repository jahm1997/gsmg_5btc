#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ataque exhaustivo a salph_inner: anstoo, salvation, doble-SHA256, y modos alternativos."""
import base64, hashlib, itertools
from Crypto.Cipher import AES
from gsmg_oracle import evaluar_candidato_aes, racha_imprimible, check_secp256k1_privkey, unpad_pkcs7

SALPH = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")
salt = SALPH[8:16]; ct = SALPH[16:]
b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

def evp(pw, salt, md, key_len, iv_len):
    out=b""; d=b""
    while len(out)<key_len+iv_len:
        d=hashlib.new(md, d+pw+salt).digest(); out+=d
    return out[:key_len], out[key_len:key_len+iv_len]

hits = 0
def _check_pt(pt_raw, label):
    global hits
    pt_unpad = unpad_pkcs7(pt_raw)
    for pt in (pt_unpad, pt_raw):
        if not pt:
            continue
        if racha_imprimible(pt) >= 24:
            print(f"\n★★★ ¡ABIERTO (racha>=24)! [{label}] -> {pt[:120]!r}")
            hits += 1; return True
        if len(pt) in (32, 64):
            for off in range(0, len(pt), 32):
                ok, addr = check_secp256k1_privkey(pt[off:off+32])
                if ok:
                    print(f"\n★★★ ¡ABIERTO (SECP256K1 {addr})! [{label}]")
                    hits += 1; return True
    return False

def try_pass(pw, label):
    global hits
    pw_b = pw.encode()
    for md in ('md5','sha256'):
        res = evaluar_candidato_aes(SALPH, pw_b, md=md)
        if res and res.get("valido"):
            print(f"\n★★★ ¡ABIERTO (gsmg_oracle)! [{label} md={md}] -> {res}")
            hits += 1; return True
        # AES-128 y ECB
        for kl,ivl in ((32,16),(16,16)):
            k,iv = evp(pw_b, salt, md, kl, ivl)
            for mode, ivv in [("CBC", iv), ("ECB", None)]:
                if kl == 32 and mode == "CBC":
                    continue
                try:
                    c = AES.new(k, AES.MODE_CBC, ivv) if ivv is not None else AES.new(k, AES.MODE_ECB)
                    if _check_pt(c.decrypt(ct), f"{label} md={md} key={kl*8}bit {mode}"):
                        return True
                except Exception:
                    pass
    return False

def try_direct_key(key32, label):
    for iv in (b"\x00"*16, salt+b"\x00"*8, salt.hex().encode()[:16]):
        try:
            pt = AES.new(key32, AES.MODE_CBC, iv).decrypt(ct)
            if _check_pt(pt, f"direct-key {label} iv={iv.hex()[:8]}"):
                return True
        except Exception:
            pass
    return False

# ---- base de candidatos ----
base = set()
# anstoo y sus lecturas
for w in ["anstoo","santo","santa","sanctus","santus","santos","santo","stoan","tonas","onas","sant",
          "11419201515","114192000","1141920","149055","149000","ans","answer","answertoo","ans2","s2"]:
    base.add(w)
# salvation-themed
for w in ["salvation","saved","savior","saviour","redemption","redeemed","grace","mercy","faith",
          "hope","love","eternal","eternity","heaven","soul","spirit","holy","saint","sanctus",
          "blessed","blessing","amen","hallelujah","praise","glory","peace","forgiven","forgiveness",
          "salvacion","salvador","santificado","dios","jesus","cristo","god","cross","resurrection"]:
    base.add(w)
# tokens y palabras del puzzle
for w in ["matrixsumlist","enter","lastwordsbeforearchichoice","thispassword","sha256","shabef",
          "theone","ourfirsthintisyourlastcommand","yourlastcommand","firsthint","lastcommand",
          "yellowblueprimes","yinyang","yingyang","ying yang","yin yang","lucy","Lucy","gsmg","GSMG",
          "globallysupportingmygeneration","helpusbuildit","usguysatgsmg","purple","purplepill",
          "candyflipping","candy flipping","lsd","LSD","whiterabbit","white rabbit","alice",
          "aliceinwonderland","theflowerblossomsthroughwhatseemstobeaconcretesurface",
          "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple","causality",
          "matrix","neo","oracle","architect","rabbit","the rabbit","followthewhiterabbit",
          "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
          "818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402",
          "610876654997879","8108108736759668","58765643787767","78597535657667",
          "72331477179103127151167191","233147127","77179103151167191","BYYYBBBYBBB"]:
    base.add(w)

# ---- generar variantes: raw, lower, sha256, doble-sha256 ----
cands = set()
for w in base:
    for v in [w, w.lower(), w.upper()]:
        cands.add(v)
        cands.add(hashlib.sha256(v.encode()).hexdigest())
        cands.add(hashlib.sha256(hashlib.sha256(v.encode()).digest()).hexdigest())
# sha256 de la sal y del base64
cands.add(hashlib.sha256(salt.hex().encode()).hexdigest())
cands.add(hashlib.sha256(b64.encode()).hexdigest())
cands.add(hashlib.sha256(hashlib.sha256(b64.encode()).digest()).hexdigest())
# concatenaciones de anstoo/santo con thispassword/enter
for a in ["anstoo","santo","santa","sanctus","salvation","sha256"]:
    for b in ["thispassword","enter","matrixsumlist","lastwordsbeforearchichoice"]:
        for sep in ("","-","_"):
            s = a+sep+b
            cands.add(s)
            cands.add(hashlib.sha256(s.encode()).hexdigest())

cands = sorted(cands)
print(f"Probando {len(cands)} candidatos contra salph_inner (passphrase + modos)...")
for c in cands:
    if try_pass(c, c[:40]): break

# clave directa (SHA256 bytes)
print("\nProbando clave directa (SHA256 bytes como key)...")
for w in list(base)[:200]:
    k32 = hashlib.sha256(w.encode()).digest()
    if try_direct_key(k32, w[:40]): break

print(f"\nTotal aberturas: {hits}")
if hits==0:
    print("Sin éxito en ninguna variante.")
