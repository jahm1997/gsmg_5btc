#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import base64, hashlib, os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
raw_c = open(os.path.join(BASE_DIR, "ct_cosmic.txt"), "rb").read().strip()
blob_c = base64.b64decode(raw_c)
SALT = blob_c[8:16]
CT = blob_c[16:]

pw = "23711131723519 matrixsumlist lastwordsbeforearchichoice ying yang"

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

for md in ("sha256", "md5"):
    k, iv = evp(pw, SALT, md)
    d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
    p = d.update(CT) + d.finalize()
    pad = p[-1]
    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
        pt = p[:-pad]
        print(f"KDF: {md}, len: {len(pt)}")
        printable = sum(1 for b in pt if 32 <= b < 127)
        print(f"Printable ratio: {printable / len(pt):.4f}")
        print("First 200 bytes:", pt[:200])
        # Look for Base58 characters
        import re
        wif_candidates = re.findall(rb'[5KL][1-9A-HJ-NP-Za-km-z]{50,52}', pt)
        print("WIF matches found:", wif_candidates)

