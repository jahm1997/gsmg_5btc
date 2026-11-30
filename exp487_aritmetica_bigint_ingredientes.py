#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 487 — Aritmetica de enteros grandes (+, -, XOR) entre los ingredientes numericos del puzzle:
- matrixsumlist: 6108766549978798108108736759668
- agda: 174161018595377387932283725836301293648834223172419022725145445
- cfob: 36026487402470099740341006948
- ciaobellao (big-endian int)
- yellowblueprimes (143, 157, 143157, 157143, 24, 76, 2476, 7624, 95, 2348346, 23571113171923, 479, 484)
- yinyang / 86 / 8686 / 140 / 101 / 159
Evaluado como decimal, hex, bytes crudos y SHA-256 sobre salph, p32 y cosmic.
"""

import base64
import hashlib
import os
import time
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        raw = f.read().strip()
    return base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw


CT_SALPH = load_ct("ct_salphaseion.txt")
CT_P32 = load_ct("ct_p32_trailing.txt")
CT_COSMIC = load_ct("ct_cosmic.txt")


def to_bytes(n: int) -> bytes:
    if n <= 0:
        return b"\x00"
    return n.to_bytes((n.bit_length() + 7) // 8, "big")


def main():
    t0 = time.time()
    MAT = 6108766549978798108108736759668
    AGDA = 174161018595377387932283725836301293648834223172419022725145445
    CFOB = 36026487402470099740341006948
    CIAO = int.from_bytes(b"ciaobellao", "big")

    ybs = [143, 157, 143157, 157143, 24, 76, 2476, 7624, 95, 2348346, 23571113171923, 479, 484]
    lws = [CIAO, AGDA, CFOB]
    extras = [0, 86, 8686, 140, 101, 159]

    vals: set[int] = set()
    for yb in ybs:
        for lw in lws:
            for ex in extras:
                # 3-way and 4-way +, -, ^
                vals.add(yb + MAT + lw + ex)
                vals.add(abs(MAT + lw - yb - ex))
                vals.add(yb ^ MAT ^ lw ^ ex)
                vals.add((yb + MAT + lw) ^ ex)
                vals.add((MAT ^ lw) + yb + ex)
                vals.add(abs((MAT - lw) ^ yb ^ ex))

    cands: set[bytes] = set()
    for v in vals:
        s = str(v).encode("ascii")
        cands.add(s)
        cands.add(hashlib.sha256(s).hexdigest().encode("ascii"))
        b = to_bytes(v)
        cands.add(b)
        cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))
        hx = b.hex().encode("ascii")
        cands.add(hx)
        cands.add(hashlib.sha256(hx).hexdigest().encode("ascii"))

    print(f"[EXP 487] Evaluando {len(cands)} candidatos unicos sobre salph, p32 y cosmic (sha256 + md5)...")
    hits = []
    for cand in cands:
        for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32), ("cosmic", CT_COSMIC)):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res is not None:
                    hits.append((bname, md, cand[:60], res))
                    print(f"  [HIT!] {bname} {md} cand={cand[:60]} -> {res['tipo']} | {res['pt'][:60]}")

    print(f"[RESUMEN EXP 487] Tiempo: {time.time() - t0:.2f}s | Candidatos: {len(cands)} | Hits: {len(hits)}")


if __name__ == "__main__":
    main()
