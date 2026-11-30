#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 485 — Otros angulos:
1. Permutaciones y combinaciones de los 4 bloques decodificados de SalPhaseIon
   (matrixsumlist, lastwordsbeforearchichoice, thispassword, enter + sus valores decimales)
   y sus SHA-256 sobre salph_inner y p32_trailing.
2. Nihilist / Vigenere mod 9 (1..9) sobre dbbi en 7x13 (probando restar la moda de cada columna
   ['b','e','h','g','b','f','b','e','c','h','b','e','g'] y variantes) para ver si emerge
   un patron 1..9 de texto o ASCII.
"""

import base64
import hashlib
import itertools
import json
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

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]


def main():
    t0 = time.time()

    # 1. 4 bloques de SalPhaseIon
    names = ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "enter"]
    vals = ["6108766549978798108108736759668", "ciaobellao", "36026487402470099740341006948", "enter"]
    cands: set[bytes] = set()

    for group in (names, vals):
        for r in (2, 3, 4):
            for perm in itertools.permutations(group, r):
                for sep in ("", " ", "\n"):
                    s = sep.join(perm)
                    cands.add(s.encode("utf-8"))
                    cands.add(hashlib.sha256(s.encode("utf-8")).hexdigest().encode("ascii"))

    # Tambien mezclas de nombre=valor
    for sep1 in ("", "=", ":"):
        for sep2 in ("", " ", "\n"):
            pairs = [f"{n}{sep1}{v}" for n, v in zip(names, vals)]
            s = sep2.join(pairs)
            cands.add(s.encode("utf-8"))
            cands.add(hashlib.sha256(s.encode("utf-8")).hexdigest().encode("ascii"))

    print(f"[EXP 485] Evaluando {len(cands)} candidatos de los 4 bloques SalPhaseIon sobre salph y p32...")
    hits = []
    for cand in cands:
        for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32)):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res is not None:
                    hits.append((bname, md, cand[:60], res))
                    print(f"  [HIT!] {bname} {md} cand={cand[:60]} -> {res['tipo']} | {res['pt'][:60]}")

    # 2. DBBI 7x13 resta de moda por columna mod 9
    modes = "behgbfbechebg"  # moda de cada una de las 13 columnas
    grid = [DBBI[r * 13 : (r + 1) * 13] for r in range(7)]
    print("\n[DBBI 7x13 - MODA COLUMNA mod 9 (0..8)]")
    for r in range(7):
        row_diff = "".join(str((ord(grid[r][c]) - 97 - (ord(modes[c]) - 97)) % 9) for c in range(13))
        print(f"  r{r}: {row_diff}")

    print(f"\n[RESUMEN EXP 485] Tiempo: {time.time() - t0:.2f}s | Hits AES: {len(hits)}")


if __name__ == "__main__":
    main()
