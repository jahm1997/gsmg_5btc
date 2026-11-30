#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 486 — Combinacion por hash-chain y zero-out/primos sobre los ingredientes de H8:
1. SHA-256 por ingrediente (hex y raw) concatenado y re-hasheado, en 3 y 4 ingredientes.
2. Variantes de matrixsumlist sin ceros ('6187...') y suma (101101 / 202) + yellowblueprimes
   (249519 / 952348346 / 7624 / 143157 / smoeese.l / .lsmoeese) + lastwords.
3. Zero-out ('0') y borrado en indices primos (0-based y 1-based) de las cadenas candidatas.
Evaluado sobre salph_inner, p32_trailing y cosmic (sha256 + md5).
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


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(n ** 0.5) + 1):
        if n % d == 0:
            return False
    return True


def h256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def main():
    t0 = time.time()

    ybs = [
        "143157", "157143", "2476", "7624", "952348346", "234834695",
        ".lsmoeese", "smoeese.l", "51923711131723", "23571113171923",
        "4015216245688104136184", "yellowblueprimes",
    ]
    mats = [
        "6108766549978798108108736759668",
        "6187665499787981818736759668",  # sin ceros
        "101101",
        "202",
        "matrixsumlist",
    ]
    lws = [
        "ciaobellao",
        "ireallyhopeyouretheone",
        "ireallyhopeyouretheoneciaobellao",
        "goodluckneverthelessireallyhopeyouretheone",
        "lastwordsbeforearchichoice",
    ]
    yys = ["", "8686", "159", "915", "yinyang", "yingyang"]

    cands: set[bytes] = set()
    for yb in ybs:
        for mat in mats:
            for lw in lws:
                for yy in yys:
                    parts = [yb, mat, lw] + ([yy] if yy else [])
                    # 1. Concatenacion directa + sha256
                    s = "".join(parts)
                    cands.add(s.encode("utf-8"))
                    cands.add(h256_hex(s).encode("ascii"))
                    # 2. Hash por ingrediente -> concatenar hex -> sha256
                    hs = "".join(h256_hex(p) for p in parts)
                    cands.add(hs.encode("ascii"))
                    cands.add(h256_hex(hs).encode("ascii"))
                    # 3. Zero-out / borrado en indices primos (solo cuando yy == "" para acotar)
                    if not yy:
                        z1 = "".join("0" if is_prime(i + 1) else ch for i, ch in enumerate(s))
                        d1 = "".join(ch for i, ch in enumerate(s) if not is_prime(i + 1))
                        cands.add(z1.encode("utf-8"))
                        cands.add(h256_hex(z1).encode("ascii"))
                        cands.add(d1.encode("utf-8"))
                        cands.add(h256_hex(d1).encode("ascii"))

    print(f"[EXP 486] Evaluando {len(cands)} candidatos unicos sobre salph, p32 y cosmic (sha256 + md5)...")
    hits = []
    for cand in cands:
        for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32), ("cosmic", CT_COSMIC)):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res is not None:
                    hits.append((bname, md, cand[:60], res))
                    print(f"  [HIT!] {bname} {md} cand={cand[:60]} -> {res['tipo']} | {res['pt'][:60]}")

    print(f"[RESUMEN EXP 486] Tiempo: {time.time() - t0:.2f}s | Candidatos: {len(cands)} | Hits: {len(hits)}")


if __name__ == "__main__":
    main()
