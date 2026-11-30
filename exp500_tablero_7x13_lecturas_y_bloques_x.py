#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 500 — Paso 5:
1. Lecturas geometricas no lineales de la matriz 7x13 (columnas, serpiente H/V,
   espiral, diagonales, rotaciones) cruzando dbbi <-> M91 (+ / - mod 26) y releyendo s0.
2. Las 5! = 120 permutaciones de los 5 bloques entre 'x' de s0
   (['cpkwgbna', 'dgjgdunnvmpabtafpaa', 'mjylzbuwerdn', 'ydeskuob', 'camvdjlqtsga'])
   con y sin 'x', espacio, y prefijo 'youwon'/'vozijbdtiqbrgveomznbcyouwon'.
Evalua IC, palabras inglesas reales y verifica en gsmg_oracle.py.
"""

import base64
import hashlib
import itertools
import json
import os
from collections import Counter
import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
S0 = "".join(chr(((ord(DBBI[i]) - ord(M91[i])) % 26) + 97) for i in range(91))

ENGLISH_WORDS = [
    "that", "with", "this", "from", "they", "have", "were", "been", "their", "what",
    "when", "your", "more", "will", "there", "about", "which", "would", "make", "like",
    "time", "just", "know", "take", "into", "year", "good", "some", "could", "them",
    "other", "than", "then", "look", "only", "come", "over", "think", "also", "back",
    "after", "work", "first", "well", "even", "want", "because", "these", "give", "most",
    "bitcoin", "private", "seed", "matrix", "rabbit", "white", "half", "better",
    "password", "answer", "command", "oracle", "queen", "king", "chess", "board",
    "youwon", "desk", "quit", "fead", "seeds", "quick", "enter", "lord", "live", "funds",
]

def ic(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    c = Counter(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))

def find_words(s: str):
    return [w for w in ENGLISH_WORDS if w in s]

def get_7x13_orders():
    R, C = 7, 13
    orders = {}
    orders["row_lr"] = [r * C + c for r in range(R) for c in range(C)]
    orders["row_rl"] = [r * C + c for r in range(R) for c in reversed(range(C))]
    orders["row_bot"] = [r * C + c for r in reversed(range(R)) for c in range(C)]
    orders["col_tb"] = [r * C + c for c in range(C) for r in range(R)]
    orders["col_bt"] = [r * C + c for c in range(C) for r in reversed(range(R))]
    orders["col_rl_tb"] = [r * C + c for c in reversed(range(C)) for r in range(R)]
    orders["snake_h"] = [r * C + (c if r % 2 == 0 else C - 1 - c) for r in range(R) for c in range(C)]
    orders["snake_v"] = [(r if c % 2 == 0 else R - 1 - r) * C + c for c in range(C) for r in range(R)]

    # Espiral horaria desde (0,0)
    top, bot, left, right = 0, R - 1, 0, C - 1
    sp = []
    while top <= bot and left <= right:
        for c in range(left, right + 1): sp.append(top * C + c)
        top += 1
        for r in range(top, bot + 1): sp.append(r * C + right)
        right -= 1
        if top <= bot:
            for c in range(right, left - 1, -1): sp.append(bot * C + c)
            bot -= 1
        if left <= right:
            for r in range(bot, top - 1, -1): sp.append(r * C + left)
            left += 1
    orders["spiral_cw"] = sp
    orders["spiral_cw_rev"] = list(reversed(sp))

    # Diagonales (r + c = k)
    diag1 = []
    for k in range(R + C - 1):
        for r in range(R):
            c = k - r
            if 0 <= c < C:
                diag1.append(r * C + c)
    orders["diag_sum"] = diag1
    return orders

def main():
    print("=== EXP 500: PASO 5 — LECTURAS 7x13 Y PERMUTACIONES DE LOS 5 BLOQUES 'x' ===")
    orders = get_7x13_orders()
    cands = []

    print("\n--- 1. Relecturas de s0 y cruces dbbi <-> M91 bajo ordenes 7x13 ---")
    signals = []
    for oname, idx in orders.items():
        s0_re = "".join(S0[i] for i in idx)
        w_s0 = find_words(s0_re)
        if ic(s0_re) >= 0.048 or len(w_s0) >= 2:
            signals.append((ic(s0_re), f"s0[{oname}]", w_s0, s0_re))
        cands.append(s0_re)

        dbbi_re = "".join(DBBI[i] for i in idx)
        m91_re = "".join(M91[i] for i in idx)
        for tag, a, b in [("dbbi_re-M91", dbbi_re, M91), ("dbbi-M91_re", DBBI, m91_re)]:
            diff = "".join(chr(((ord(a[i]) - ord(b[i])) % 26) + 97) for i in range(91))
            summ = "".join(chr(((ord(a[i]) + ord(b[i]) - 194) % 26) + 97) for i in range(91))
            for op, txt in [("-", diff), ("+", summ)]:
                w = find_words(txt)
                val_ic = ic(txt)
                if val_ic >= 0.050 or len(w) >= 2:
                    signals.append((val_ic, f"{tag}({op})[{oname}]", w, txt))
                cands.append(txt)

    signals.sort(reverse=True)
    print(f"Lecturas con IC>=0.048/0.050 o >=2 palabras: {len(signals)}")
    for val_ic, label, w, txt in signals[:10]:
        print(f"  IC={val_ic:.5f} | {label} | words={w} | {txt[:65]}")

    # 2. Permutaciones de los 5 bloques entre 'x'
    parts = S0.split("x")
    prefix = parts[0]      # vozijbdtiqbrgveomznbcyouwon
    blocks5 = parts[1:]    # 5 bloques = 59 chars
    print(f"\n--- 2. Permutaciones de los 5 bloques entre 'x' (5! = 120) ---")
    for perm in itertools.permutations(blocks5):
        joined = "".join(perm)
        joined_x = "x".join(perm)
        joined_sp = " ".join(perm)
        cands.extend([
            joined, joined_x, joined_sp,
            "youwon" + joined, "youwonx" + joined_x, "youwon " + joined_sp,
            prefix + "x" + joined_x, prefix + joined,
        ])

    cands = list(dict.fromkeys(cands))
    print(f"Total candidatos unicos para oraculo: {len(cands)}")

    blob_files = {
        "salph": "ct_salphaseion.txt",
        "p32": "ct_p32_trailing.txt",
        "cosmic": "ct_cosmic.txt",
    }
    blobs = {}
    for bname, fname in blob_files.items():
        with open(os.path.join(BASE_DIR, fname), "rb") as f:
            blobs[bname] = base64.b64decode(b"".join(f.read().split()))

    hits = 0
    total = 0
    for cand in cands:
        for ptype, pw in [("raw", cand.encode()), ("sha256hex", hashlib.sha256(cand.encode()).hexdigest().encode())]:
            for bname, bdata in blobs.items():
                for md in ("sha256", "md5"):
                    total += 1
                    res = gsmg_oracle.evaluar_candidato_aes(bdata, pw, md=md)
                    if res is not None:
                        hits += 1
                        print(f"[HIT!] {bname} | md={md} | {ptype} | cand={cand[:50]} | {res['tipo']}")
    print(f"Evaluacion oracular completada: {total} pruebas -> {hits} hits.")

if __name__ == "__main__":
    main()
