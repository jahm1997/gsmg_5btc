#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 165: Asalto Estructural a salph_inner (y p32_trailing) vía
interacción de yellowblueprimes (479/484), thispassword (cfob) y el bloque de 6 letras de faed (#FEFEFE)
aplicando el operador 'shabef' (SHA-256 Before).

GSMG.IO 5 BTC Puzzle - Strict Compliance
"""

import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

def load_oracle(fn):
    p = os.path.join("puzzles/gsmg_5btc", fn)
    raw = open(p, "rb").read().strip()
    data = base64.b64decode(raw)
    assert data[:8] == b"Salted__"
    return data[8:16], data[16:]

salph_salt, salph_ct = load_oracle("ct_salphaseion.txt")
p32_salt, p32_ct = load_oracle("ct_p32_trailing.txt")
cosmic_salt, cosmic_ct = load_oracle("ct_cosmic.txt")

oracles = {
    "salph_inner": (salph_salt, salph_ct),
    "p32_trailing": (p32_salt, p32_ct),
}

def openssl_kdf(password_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    digest_mod = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = digest_mod(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# 1. Ingredientes canónicos aislados
# A) our first hint: yellowblueprimes
ybp_variants = [
    "479484",
    "479_484",
    "479-484",
    "479 484",
    "484479",
    "963",
    "479",
    "484",
    "bhgfceeba",
    "bbbbgaebhhffcci",
    "bhgfceebabbbbgaebhhffcci",
    "bbbbgaebhhffccibhgfceeba",
    "yellowblueprimes",
    "theseedisplanted",
]

# B) thispassword (resultado certificado de cfob)
pw_variants = [
    "thispassword",
    "this password",
    "thispassword\n",
    "cfob",
    "cfobfdhgdobdgooiigdocdaoofidh",
    "lastwordsbeforearchichoice",
    "ciaobellao",
]

# C) Bloques de 6 letras de faed asociados a la celda #FEFEFE
# 570 letras / 95 celdas cero = 6 letras exactas por celda
faed_blocks = [
    "egdebh",         # Col-major (#24 de 95, índice 64)
    "iicecb",         # Row-major (#52 de 95, índice 104)
    "eieeec",         # Espiral P0 (#77 de 95)
    "eifgbf",         # Espiral Ulam (#12 de 95)
    "574528",         # egdebh como números 1..9
    "993532",         # iicecb como números
    "point to yin",
    "pointtoyin",
    "bit here reverse",
    "bitherereverse",
    "",               # opción sin bloque 6
]

# D) Construcción de combinaciones
candidates = set()

# D.1) Ensambles directos de 3 piezas: [YBP] [SEP] [THISPW] [SEP] [FAED6]
separators = ["", " ", "_", "-", "\n", ":"]

for y in ybp_variants:
    for p in pw_variants:
        for f in faed_blocks:
            for s in separators:
                # Orden 1: YBP + P + F
                if f:
                    candidates.add(f"{y}{s}{p}{s}{f}")
                    candidates.add(f"{p}{s}{y}{s}{f}")
                    candidates.add(f"{f}{s}{p}{s}{y}")
                    candidates.add(f"{y}{s}{f}")
                    candidates.add(f"{f}{s}{y}")
                    candidates.add(f"{p}{s}{f}")
                    candidates.add(f"{f}{s}{p}")
                else:
                    candidates.add(f"{y}{s}{p}")
                    candidates.add(f"{p}{s}{y}")

# D.2) Aplicación del operador 'shabef' (SHA-256 Before):
# shabef hint -> sha256(hint) concatenado con el resto
shabef_cands = set()
for c in list(candidates):
    shabef_cands.add(c)
    # Forma estándar del puzzle en Fases 2, 3, 3.2: hex(sha256(c))
    h = hashlib.sha256(c.encode("utf-8")).hexdigest()
    shabef_cands.add(h)
    shabef_cands.add(h.upper())

# D.3) Casos especiales shabef cruzado:
# sha256(ybp) + thispassword, sha256(ybp) + "\n" + thispassword, etc.
for y in ["479484", "479_484", "484479", "963", "bhgfceebabbbbgaebhhffcci", "theseedisplanted"]:
    hy = hashlib.sha256(y.encode("utf-8")).hexdigest()
    for p in ["thispassword", "ciaobellao", "egdebh", "iicecb"]:
        hp = hashlib.sha256(p.encode("utf-8")).hexdigest()
        shabef_cands.add(f"{hy}{p}")
        shabef_cands.add(f"{hy}\n{p}")
        shabef_cands.add(f"{hy}_{p}")
        shabef_cands.add(f"{p}{hy}")
        shabef_cands.add(f"{hy}{hp}")
        shabef_cands.add(hashlib.sha256(f"{hy}{p}".encode("utf-8")).hexdigest())

print(f"Total de candidatos únicos a evaluar en Exp 165: {len(shabef_cands)}")

total_ops = 0
hits = []

for oname, (salt, ct) in oracles.items():
    print(f"\n--- Probando Oráculo 80B: {oname} ---")
    for cand in shabef_cands:
        pw_bytes = cand.encode("utf-8")
        for md in ("sha256", "md5"):
            total_ops += 1
            try:
                k, iv = openssl_kdf(pw_bytes, salt, md=md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ HIT CONFIRMADO EN {oname} (kdf={md}) ★★★]")
                        print(f"Password: {cand}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                        hits.append((oname, md, cand, clean))
            except Exception:
                pass

print(f"\n==========================================")
print(f"Total de operaciones AES evaluadas en Exp 165: {total_ops}")
print(f"Total de aciertos: {len(hits)}")
if not hits:
    print("Ninguna combinación abrió los oráculos de 80B.")

