#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 471 — Analisis estructural profundo de dbbi (91) y faed (570) en crudo (a..i)
1. Distribucion exacta de frecuencias a..i en dbbi y faed.
2. Autocorrelacion (coincidencias a lag k = 1..40) para detectar periodicidad/ancho de grilla.
3. Control Monte Carlo para dbbi VIC(1,4) -> 84 tokens (IC=0.1403 vs barajado).
4. Conversion Base-9 (a..i -> 0..8) y Base-10 (a..i -> 1..9) a BigInt -> bytes/hex/ASCII/EBCDIC
   (directo, reverso, complemento 8-x, y chequeo secp256k1 por si hay clave de 32B).
"""

import json
import os
import random
from collections import Counter
from gsmg_oracle import check_secp256k1_privkey, racha_imprimible

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    bloques = json.load(f)

DBBI = bloques["dbbi"]
FAED = bloques["faed"]


def ic(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def vic_split(s: str, e1: str, e2: str):
    toks = []
    i = 0
    while i < len(s):
        if s[i] in (e1, e2) and i + 1 < len(s):
            toks.append(s[i : i + 2])
            i += 2
        else:
            toks.append(s[i])
            i += 1
    return toks


def autocorr(s: str, max_lag: int = 35):
    n = len(s)
    res = []
    for k in range(1, min(max_lag + 1, n)):
        matches = sum(1 for i in range(n - k) if s[i] == s[i + k])
        rate = matches / (n - k)
        res.append((rate, k, matches))
    res.sort(reverse=True)
    return res[:8]


def inspect_bytes(label: str, b: bytes):
    r_asc = racha_imprimible(b)
    has_salted = b"Salted__" in b
    secp_hits = []
    if len(b) >= 32:
        for off in range(len(b) - 31):
            ok, w = check_secp256k1_privkey(b[off : off + 32])
            if ok:
                secp_hits.append((off, w))
    print(f"  [{label}] len={len(b)}B racha_ascii={r_asc} salted={has_salted} secp={secp_hits} head_hex={b[:16].hex()}")
    if r_asc >= 8:
        print(f"    ascii_preview: {b.decode('latin1', errors='replace')[:100]}")


def main():
    print("=== 1. FRECUENCIAS a..i ===")
    for name, s in (("DBBI (91)", DBBI), ("FAED (570)", FAED)):
        c = Counter(s)
        row = " ".join(f"{ch}:{c[ch]:3d}" for ch in "abcdefghi")
        print(f"  {name}: {row} | IC={ic(s):.5f}")

    print("\n=== 2. AUTOCORRELACION (TOP 8 LAGS) ===")
    for name, s in (("DBBI", DBBI), ("FAED", FAED)):
        top = autocorr(s, 35)
        print(f"  {name}: " + ", ".join(f"lag={k}({r*100:.1f}%)" for r, k, _ in top))

    print("\n=== 3. MONTE CARLO DBBI VIC(a,d) = (1,4) -> 84 TOKENS ===")
    toks14 = vic_split(DBBI, "a", "d")
    ic14 = ic(toks14)
    rng = random.Random(77)
    chars = list(DBBI)
    ge = 0
    ics = []
    for _ in range(2000):
        rng.shuffle(chars)
        v = ic(vic_split("".join(chars), "a", "d"))
        ics.append(v)
        if v >= ic14:
            ge += 1
    print(f"  IC real={ic14:.5f} (len={len(toks14)}, uniq={len(set(toks14))}) | media barajado={sum(ics)/len(ics):.5f} | P={ge/len(ics):.4f}")

    print("\n=== 4. CONVERSIONES BASE-9 (0..8) Y BASE-10 (1..9) -> BYTES ===")
    for name, s in (("dbbi", DBBI), ("faed", FAED)):
        s08 = "".join(str(ord(c) - 97) for c in s)
        s19 = "".join(str(ord(c) - 96) for c in s)
        s08_comp = "".join(str(8 - (ord(c) - 97)) for c in s)
        for tag, num_s, base in (
            (f"{name}_b9_08", s08, 9),
            (f"{name}_b9_08_rev", s08[::-1], 9),
            (f"{name}_b9_comp", s08_comp, 9),
            (f"{name}_b10_19", s19, 10),
            (f"{name}_b10_19_rev", s19[::-1], 10),
        ):
            val = int(num_s, base)
            blen = (val.bit_length() + 7) // 8
            raw = val.to_bytes(blen, "big")
            inspect_bytes(tag, raw)
            inspect_bytes(tag + "_le", raw[::-1])


if __name__ == "__main__":
    main()
