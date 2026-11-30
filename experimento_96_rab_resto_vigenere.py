#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 96 (generado por el agente): el resto tras 'RAB' como ciphertext.
- Vigenere / Beaufort sobre alfabeto VIC con claves RAB, RABBIT, LUCY, 1812...
- Los 104 digitos, sel_a, sel_b como claves e ingredientes.
- Validacion contra salph_inner, p32_trailing y cosmic (EVP_BytesToKey MD5/SHA256).
"""
import hashlib, base64, os, itertools

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(filename):
    with open(os.path.join(BASE_DIR, filename), "rb") as f:
        data = f.read().strip()
    if data.startswith(b"Salted__"):
        return data
    try:
        d = base64.b64decode(data)
        if d.startswith(b"Salted__"):
            return d
    except Exception:
        pass
    return data

salph = load_oracle("ct_salphaseion.txt")
p32 = load_oracle("ct_p32_trailing.txt")
cosmic = load_oracle("ct_cosmic.txt")

def evp(pw, salt, md="md5"):
    digest = hashlib.md5 if md == "md5" else hashlib.sha256
    dtmp = b""; key_iv = b""
    while len(key_iv) < 48:
        h = digest()
        if dtmp: h.update(dtmp)
        h.update(pw); h.update(salt)
        dtmp = h.digest(); key_iv += dtmp
    return key_iv[:32], key_iv[32:48]

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

def ratio(b):
    return sum(1 for x in b if 32 <= x <= 126 or x in (10, 13)) / max(1, len(b))

hits = []
def try_dec(target, passphrase, label):
    salt = target[8:16]; ct = target[16:]
    if not isinstance(passphrase, bytes):
        passphrase = str(passphrase).encode()
    for md in ("md5", "sha256"):
        key, iv = evp(passphrase, salt, md)
        try:
            dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
            pt = dec.update(ct) + dec.finalize()
        except Exception:
            continue
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            pt = pt[:-pad]
        if len(pt) > 8 and ratio(pt) > 0.85:
            msg = f"*** HIT {label} [{md}] -> {pt[:300]!r}"
            print(msg)
            hits.append((label, md, pt))
            return True
    return False

# ---- reconstruir tail_digits y textos ----
inv_table = {
    'F':'0','U':'2','B':'3','C':'5','D':'6','O':'7','R':'8','A':'9',
    'L':'11','E':'12','T':'13','H':'14','I':'15','N':'16','G':'17','K':'18','Y':'19',
    'M':'40','V':'41','P':'42','S':'43','J':'45','Q':'46','Z':'47','X':'48','W':'49'}
table = {
    '0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A','10':'.',
    '11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
    '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W'}

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga".upper()
tail_digits = "".join(inv_table.get(c, "") for c in tail_64)
assert len(tail_digits) == 104, len(tail_digits)

import json
abba1 = json.load(open(os.path.join(BASE_DIR, "bloques_salphaseion.json")))["abba1"]

sel_a = "".join(tail_digits[i] for i, c in enumerate(abba1) if c == 'a')
sel_b = "".join(tail_digits[i] for i, c in enumerate(abba1) if c == 'b')

def decode_vic(d):
    out=[]; i=0
    while i < len(d):
        c = d[i]
        if c in ('1','4') and i+1 < len(d):
            out.append(table.get(d[i:i+2], '?')); i += 2
        else:
            out.append(table.get(c, '?')); i += 1
    return ''.join(out)

ray = decode_vic(sel_a)          # .RABNARVODNHUBYAXVA.KDNXUORA.CNBOA
print("RAB text:", ray)

# resto tras 'RAB'
idx = ray.find("RAB")
resto = ray[idx+3:].replace(".", "")
resto = ''.join(ch for ch in resto if ch.isalpha())
print("Resto (solo letras):", resto, len(resto))

# ---- alfabeto VIC 26 letras para Vigenere/Beaufort ----
VIC = "FUBCDORALETHINGKYMVPSJQZXW"
IDX = {c:i for i,c in enumerate(VIC)}

def vig_dec(cipher, key, mode="vig"):
    out = []
    k = [IDX[c] for c in key.upper() if c in IDX]
    for i, ch in enumerate(cipher):
        if ch not in IDX:
            out.append(ch); continue
        c = IDX[ch]; kk = k[i % len(k)]
        if mode == "vig":
            p = (c - kk) % 26
        elif mode == "beau":
            p = (kk - c) % 26
        else:  # autokey-ish sum
            p = (c + kk) % 26
        out.append(VIC[p])
    return ''.join(out)

keys = ["RAB","RABBIT","LUCY","LUCI","SALVATION","YINYANG","YINGYANG","THEONE",
        "THISPASSWORD","ENTER","MATRIX","NEO","CONEJO","WHITERABBIT","GSMG","ORACLE",
        "ARCHITECT","CAUSALITY","BETTERHALF","HALF","PURPLE","LSD"]

cands = {}
# Vigenere/Beaufort del resto
for k in keys:
    for mode in ("vig","beau","sum"):
        cands[f"{mode}:{k}:resto"] = vig_dec(resto, k, mode)
# y del texto entero sin dots
full = ''.join(ch for ch in ray if ch.isalpha())
for k in keys:
    for mode in ("vig","beau"):
        cands[f"{mode}:{k}:full"] = vig_dec(full, k, mode)

# otros derivados
cands["tail_digits"] = tail_digits
cands["sel_a_digits"] = sel_a
cands["sel_b_digits"] = sel_b
cands["rab_text"] = ''.join(ch for ch in ray if ch.isalpha())
cands["rab_resto"] = resto
cands["tail_64"] = tail_64
cands["concat104_abba"] = "".join(
    str((int(tail_digits[i]) + (0 if c=='a' else 1)) % 10) for i,c in enumerate(abba1))

print(f"\nCandidatos generados: {len(cands)}")

for name, val in cands.items():
    b = val.encode()
    variants = [val, val.lower(), val.upper(),
                hashlib.sha256(b).hexdigest(),
                hashlib.sha256(hashlib.sha256(b).digest()).hexdigest()]
    for v in variants:
        for oracle, oname in ((salph,"salph"), (p32,"p32"), (cosmic,"cosmic")):
            try_dec(oracle, v, f"{oname}|{name}|{str(v)[:24]}")

print(f"\nTOTAL HITS: {len(hits)}")
