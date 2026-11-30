#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import base64, hashlib, os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
raw = open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "rb").read().strip()
try: blob = base64.b64decode(raw)
except: blob = raw
salt = blob[8:16]; ct = blob[16:]

def evp(pw_str, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test(pw):
    for md in ("sha256", "md5"):
        k, iv = evp(pw, md)
        d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
        try:
            p = d.update(ct) + d.finalize()
            pad = p[-1]
            if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                pt = p[:-pad]
                printable = sum(1 for b in pt if 32 <= b < 127)
                print(f"PAD HIT! pw='{pw[:20]}...', md={md}, len={len(pt)}, ratio={printable/len(pt):.2f}")
                print(f"Bytes: {pt}")
        except: pass

# Claves de la fase 3.2
PW32 = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
test(PW32)
test(hashlib.sha256(PW32.encode()).hexdigest())
test("THEMATRIXHASYOU")
test("thematrixhasyou")
test(hashlib.sha256(b"THEMATRIXHASYOU").hexdigest())
test(hashlib.sha256(b"thematrixhasyou").hexdigest())
test("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple")
test(hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest())
print("Fin test claves directas.")

