# -*- coding: utf-8 -*-
"""
Experimento 88: Mecanismo 3 - Mecanica de Combinacion Criptografica:
1. XOR de hashes SHA-256 de los 4 ingredientes (32 bytes raw, hex lower, hex upper)
2. XOR de pares: sha256(ybp + msl) ^ sha256(lw + yy)
3. HMAC-SHA256: HMAC(key=yy, msg=ybp + msl + lw) y viceversa
4. Inversiones completas Yin/Yang: orden invertido de ingredientes (yy + lw + msl + ybp)
5. Reflejo especular: cada ingrediente invertido o el conjunto reflejado
Probado contra ct_cosmic.txt (1,328 bytes, salt 2d3f6fe06dc950e6) y salph_inner.
"""
import base64
import hashlib
import hmac
from itertools import product
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")
BLOBS = {}
for name, fname in [
    ("cosmic", "ct_cosmic.txt"),
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

def evp_md5(pw: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pw: bytes, salt: bytes):
    d = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d + pw + salt).digest()
    return d, d2[:16]

tested_bytes = set()
hits = 0

def check_raw(pwb: bytes, label: str):
    global hits
    if not pwb or pwb in tested_bytes: return
    tested_bytes.add(pwb)
    for bname, (salt, ct) in BLOBS.items():
        for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
            key, iv = kdf_fn(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
                if pr >= 0.65:
                    print(f"\n[¡¡¡BINGO ENCONTRADO EN MECANISMO 3!!!] {bname} | KDF={kdf_name} | {label}")
                    print(f"Texto ({len(body)} B): {body[:150]}")
                    hits += 1

YBP_LIST = ["BBBYBBBYBBY", "0x776", "yellowblueprimes"]
MSL_LIST = ["6108766549978798108108736759668", "matrixsumlist"]
LW_LIST = ["ciaobellao", "theone", "lastwordsbeforearchichoice"]
YY_LIST = [
    "yinyang", "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "lucy", "betterhalf", "42", "101010", "whiterabbit", "duckrabbit",
    "vicyouwon", "globallysupportingmygeneration", "puzzlepiece",
]

def xor2(b1, b2):
    return bytes(x ^ y for x, y in zip(b1, b2))

print(f"Evaluando combinatoria de operadores avanzados...")
for y, m, l, yy in product(YBP_LIST, MSL_LIST, LW_LIST, YY_LIST):
    # 1. XOR de 4 hashes SHA-256
    hy = hashlib.sha256(y.encode()).digest()
    hm = hashlib.sha256(m.encode()).digest()
    hl = hashlib.sha256(l.encode()).digest()
    hyy = hashlib.sha256(yy.encode()).digest()
    h_xor4 = xor2(xor2(hy, hm), xor2(hl, hyy))
    check_raw(h_xor4, "xor4_raw")
    check_raw(h_xor4.hex().encode("ascii"), "xor4_hex_lower")
    check_raw(h_xor4.hex().upper().encode("ascii"), "xor4_hex_upper")

    # 2. XOR de 2 bloques: sha256(y + m) ^ sha256(l + yy)
    h_left = hashlib.sha256((y + m).encode()).digest()
    h_right = hashlib.sha256((l + yy).encode()).digest()
    h_xor2 = xor2(h_left, h_right)
    check_raw(h_xor2, "xor2_blocks_raw")
    check_raw(h_xor2.hex().encode("ascii"), "xor2_blocks_hex")

    # 3. HMAC-SHA256 (key=yy, msg=y+m+l) y (key=y+m+l, msg=yy)
    msg1 = (y + m + l).encode()
    k1 = yy.encode()
    hmac1 = hmac.new(k1, msg1, hashlib.sha256).digest()
    check_raw(hmac1, "hmac_yy_key")
    check_raw(hmac1.hex().encode("ascii"), "hmac_yy_key_hex")

    hmac2 = hmac.new(msg1, k1, hashlib.sha256).digest()
    check_raw(hmac2, "hmac_msg_key")
    check_raw(hmac2.hex().encode("ascii"), "hmac_msg_key_hex")

    # 4. Orden inverso total (Yin-Yang inversion)
    s_rev_order = yy + l + m + y
    b_rev = s_rev_order.encode("utf-8")
    check_raw(b_rev, "rev_order_raw")
    check_raw(hashlib.sha256(b_rev).hexdigest().encode("ascii"), "rev_order_shahex")
    check_raw(hashlib.sha256(b_rev).digest(), "rev_order_sharaw")

    # 5. Separados por guion '-', barra '/', punto '.'
    for sep in ("-", "/", "."):
        s_sep = sep.join([y, m, l, yy]).encode("utf-8")
        check_raw(s_sep, f"sep_{sep}")
        check_raw(hashlib.sha256(s_sep).hexdigest().encode("ascii"), f"sep_{sep}_shahex")

print(f"Total patrones probados en Mecanismo 3: {len(tested_bytes)} ({len(tested_bytes)*6} descifrados AES) | Hits: {hits}")

