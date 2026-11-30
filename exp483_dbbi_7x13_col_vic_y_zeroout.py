#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 483 — Ataque sobre la estructura 7x13 de dbbi (lecturas por columnas col, snake_col, col_rev):
1. VIC Straddling Checkerboard (todos los 36 pares de escapes en 1..9) sobre col, snake_col, col_rev
   comparando IC de tokens contra 1,000 barajados.
2. Zero-out / borrado de cada simbolo a..i (y conjunto de primos {b,c,e,g} / no-primos {a,d,f,h,i})
   en col, snake_col, col_rev -> Base-9/Base-10 BigInt -> bytes + oraculo AES (salph, p32, cosmic).
"""

import base64
import hashlib
import json
import os
import random
import time
from collections import Counter
from itertools import combinations
from gsmg_oracle import evaluar_candidato_aes, racha_imprimible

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


def read_7x13(s: str, mode: str) -> str:
    g = [s[r * 13 : (r + 1) * 13] for r in range(7)]
    if mode == "row":
        return s
    if mode == "col":
        return "".join(g[r][c] for c in range(13) for r in range(7))
    if mode == "snake_col":
        return "".join(
            ("".join(g[r][c] for r in range(7))) if c % 2 == 0 else ("".join(g[r][c] for r in range(6, -1, -1)))
            for c in range(13)
        )
    if mode == "col_rev":
        return "".join(g[r][c] for c in range(12, -1, -1) for r in range(7))
    if mode == "col_bot_up":
        return "".join(g[r][c] for c in range(13) for r in range(6, -1, -1))
    return s


def vic_tokens(s: str, e1: str, e2: str) -> list[str]:
    toks = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] in (e1, e2) and i + 1 < n:
            toks.append(s[i : i + 2])
            i += 2
        else:
            toks.append(s[i])
            i += 1
    return toks


def ic_list(items: list[str]) -> float:
    n = len(items)
    if n < 2:
        return 0.0
    c = Counter(items)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def to_bytes(n: int) -> bytes:
    if n == 0:
        return b"\x00"
    return n.to_bytes((n.bit_length() + 7) // 8, "big")


def main():
    t0 = time.time()
    modes = ("col", "snake_col", "col_rev", "col_bot_up")
    alpha = "abcdefghi"

    print("[1. VIC CHECKERBOARD SOBRE LECTURAS 7x13]")
    rng = random.Random(42)
    best_vic = []
    for mode in modes:
        txt = read_7x13(DBBI, mode)
        for e1, e2 in combinations(alpha, 2):
            toks = vic_tokens(txt, e1, e2)
            obs_ic = ic_list(toks)
            if obs_ic >= 0.08:
                best_vic.append((obs_ic, mode, e1, e2, len(toks)))
    best_vic.sort(reverse=True)
    for obs_ic, mode, e1, e2, ntok in best_vic[:8]:
        # Null test for this (e1, e2)
        chars = list(DBBI)
        ge = 0
        null_vals = []
        for _ in range(1000):
            rng.shuffle(chars)
            nt = ic_list(vic_tokens("".join(chars), e1, e2))
            null_vals.append(nt)
            if nt >= obs_ic:
                ge += 1
        print(f"  {mode:10s} ({e1},{e2}) ntok={ntok:2d} IC={obs_ic:.5f} | shuf_mean={sum(null_vals)/1000:.5f} P={ge/1000:.4f}")

    print("\n[2. ZERO-OUT / BORRADO EN 7x13 -> BASE-8/9/10 + AES]")
    cands: set[bytes] = set()
    masks = [(ch, set(ch)) for ch in alpha] + [
        ("primes_bceg", set("bceg")),
        ("nonprimes_adfhi", set("adfhi")),
        ("be", set("be")),
    ]
    max_racha = 0
    for mode in ("row",) + modes:
        txt = read_7x13(DBBI, mode)
        for mname, mset in masks:
            for op in ("zero", "del"):
                if op == "zero":
                    # 1..9 with masked -> 0 (base 10)
                    d10 = "".join("0" if c in mset else str(ord(c) - 96) for c in txt)
                    # 0..8 with masked -> 0 (base 9 / 10)
                    d08 = "".join("0" if c in mset else str(ord(c) - 97) for c in txt)
                    seqs = [("1..9->0", d10, (10,)), ("0..8->0", d08, (9, 10))]
                else:
                    rem = "".join(c for c in txt if c not in mset)
                    if not rem:
                        continue
                    d10 = "".join(str(ord(c) - 96) for c in rem)
                    d08 = "".join(str(ord(c) - 97) for c in rem)
                    seqs = [("del_1..9", d10, (10,)), ("del_0..8", d08, (9, 10))]

                for sname, digits, bases in seqs:
                    cands.add(digits.encode("ascii"))
                    cands.add(hashlib.sha256(digits.encode("ascii")).hexdigest().encode("ascii"))
                    for base in bases:
                        val = int(digits, base)
                        b = to_bytes(val)
                        r = racha_imprimible(b)
                        if r > max_racha:
                            max_racha = r
                        if r >= 12 or b.startswith(b"Salted__"):
                            print(f"  [BYTE HIT] {mode} {mname} {sname} b{base}: racha={r} bytes={b[:50]}")
                        cands.add(b)
                        cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    print(f"  Max racha_imprimible en bytes Base-9/10: {max_racha} | Candidatos AES unicos: {len(cands)}")
    hits = []
    for cand in cands:
        for bname, ct in (("salph", CT_SALPH), ("p32", CT_P32), ("cosmic", CT_COSMIC)):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res is not None:
                    hits.append((bname, md, cand[:60], res))
                    print(f"  [AES HIT!] {bname} {md} cand={cand[:60]} -> {res['tipo']} | {res['pt'][:60]}")

    print(f"[RESUMEN EXP 483] Tiempo: {time.time() - t0:.2f}s | AES hits: {len(hits)}")


if __name__ == "__main__":
    main()
