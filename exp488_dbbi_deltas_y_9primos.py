#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 488 — Angulo nuevo sobre dbbi (91 = 7x13) y los 9 simbolos (a..i):
1. Derivadas modulares (diff mod 9, diff mod 26, cumsum mod 9, cumsum mod 26) sobre dbbi
   (lectura normal y 7x13 por columnas) buscando caidas de entropia, picos de IC o palabras.
2. Mapeo de los 9 simbolos a..i a los 9 primos <= 24 [2,3,5,7,11,13,17,19,23] y a las
   9 posiciones amarillas [5,9,10,15,18,19,21,22,24]: concatenacion decimal, sumas por fila/col
   en 7x13, producto mod 2^256, y prueba de los strings resultantes contra salph, p32 y cosmic.
"""

import base64
import hashlib
import json
import os
import time
from collections import Counter
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        raw = f.read().strip()
    return base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw


CT_SALPH = load_ct("ct_salphaseion.txt")
CT_P32 = load_ct("ct_p32_trailing.txt")
CT_COSMIC = load_ct("ct_cosmic.txt")


def ic(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def main():
    t0 = time.time()

    # 1. Derivadas y cumsum mod 9 / mod 26
    g7x13 = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    col7x13 = "".join(g7x13[r][c] for c in range(13) for r in range(7))

    print("[1. DERIVADAS Y CUMSUM EN DBBI]")
    for label, s in (("row", DBBI), ("col_7x13", col7x13)):
        nums = [ord(c) - 97 for c in s]
        d9 = [(nums[i + 1] - nums[i]) % 9 for i in range(len(nums) - 1)]
        c9 = []
        acc = 0
        for x in nums:
            acc = (acc + x) % 9
            c9.append(acc)
        d26 = "".join(chr(((nums[i + 1] - nums[i]) % 26) + 97) for i in range(len(nums) - 1))
        print(f"  {label:10s}: IC(raw)={ic(nums):.4f} | IC(diff9)={ic(d9):.4f} | IC(cumsum9)={ic(c9):.4f}")
        print(f"    diff9: {''.join(map(str, d9[:45]))}...")

    # 2. Mapeo a..i -> 9 primos <= 24 y 9 amarillas
    primes9 = [2, 3, 5, 7, 11, 13, 17, 19, 23]
    yellow9 = [5, 9, 10, 15, 18, 19, 21, 22, 24]

    cands: set[bytes] = set()
    for mname, mp in (("primes9", primes9), ("yellow9", yellow9)):
        for s in (DBBI, col7x13):
            mapped = [mp[ord(c) - 97] for c in s]
            cat = "".join(str(x) for x in mapped)
            cands.add(cat.encode("ascii"))
            cands.add(hashlib.sha256(cat.encode("ascii")).hexdigest().encode("ascii"))
            # Sumas por 7 filas de 13 y por 13 cols de 7
            rsums = "".join(str(sum(mapped[r * 13 : (r + 1) * 13])) for r in range(7))
            csums = "".join(str(sum(mapped[r * 13 + c] for r in range(7))) for c in range(13))
            for st in (rsums, csums, str(sum(mapped))):
                cands.add(st.encode("ascii"))
                cands.add(hashlib.sha256(st.encode("ascii")).hexdigest().encode("ascii"))
            # Suma mod 26 -> texto
            txt_r = "".join(chr((sum(mapped[r * 13 : (r + 1) * 13]) % 26) + 97) for r in range(7))
            txt_c = "".join(chr((sum(mapped[r * 13 + c] for r in range(7)) % 26) + 97) for c in range(13))
            print(f"  {mname} ({'row' if s == DBBI else 'col'}): row_sums_m26={txt_r} | col_sums_m26={txt_c}")

    print(f"\n[2. EVALUANDO {len(cands)} CANDIDATOS EN SALPH, P32, COSMIC]")
    hits = []
    for cand in cands:
        for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32), ("cosmic", CT_COSMIC)):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res is not None:
                    hits.append((bname, md, cand[:60], res))
                    print(f"  [HIT!] {bname} {md} cand={cand[:60]} -> {res['tipo']} | {res['pt'][:60]}")

    print(f"[RESUMEN EXP 488] Tiempo: {time.time() - t0:.2f}s | Hits: {len(hits)}")


if __name__ == "__main__":
    main()
