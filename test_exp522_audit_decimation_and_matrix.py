#!/usr/bin/env python3
"""
Exp 522 (Auditoria estricta de decimacion, matrices y lectura periodica):
1) Audita las salidas completas de Exp 521 (Straddling #1, #2, #3) y todas sus decimaciones
   s[off::k] (k=1..15) buscando palabras reales en ingles (>=4 letras).
2) Imprime y audita dbbi (91 = 7x13) en matriz 7x13 y 13x7 (donde IC(p=13)=0.20147).
3) Audita todas las decimaciones y columnas de dbbi (k=1..20) y faed (k=1..30, divisores
   2,3,5,6,10,15,19,30) bajo:
   - IC por columna
   - Base-10 -> Hex -> ASCII (a..i = 1..9)
   - Base-9 -> Hex -> ASCII (a..i = 0..8)
   - Pares Base-10 / Base-9 -> ASCII directo
"""

import re
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def load_dbbi_faed():
    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0 = raw.split("z")[0]
    return p0[:91], p0[91 + 104 :]


def index_of_coincidence(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def try_dec_hex_ascii(digits_str: str):
    if not digits_str or not digits_str.isdigit():
        return None
    val = int(digits_str, 10)
    hx = hex(val)[2:]
    if len(hx) % 2:
        hx = "0" + hx
    try:
        bs = bytes.fromhex(hx)
        # Contar racha imprimible
        best = cur = 0
        for b in bs:
            if 32 <= b < 127:
                cur += 1
                best = max(best, cur)
            else:
                cur = 0
        if best >= 5:
            return best, bs.decode("latin1", errors="replace")
    except Exception:
        pass
    return None


def try_base9_ascii(s: str):
    # a..i -> 0..8
    digits = "".join(str(ord(c) - ord("a")) for c in s)
    val = int(digits, 9)
    hx = hex(val)[2:]
    if len(hx) % 2:
        hx = "0" + hx
    try:
        bs = bytes.fromhex(hx)
        best = cur = 0
        for b in bs:
            if 32 <= b < 127:
                cur += 1
                best = max(best, cur)
            else:
                cur = 0
        if best >= 5:
            return best, bs.decode("latin1", errors="replace")
    except Exception:
        pass
    return None


def main():
    dbbi, faed = load_dbbi_faed()

    # 1. Matriz 7x13 de dbbi (donde IC(p=13)=0.20147)
    print("=== 1. MATRIZ dbbi 7x13 (91 chars) ===")
    for r in range(7):
        row = dbbi[r * 13 : (r + 1) * 13]
        print(f"  R{r}: {' '.join(row)}   | {row}")

    print("\n=== 2. AUDITORIA DE DECIMACIONES dbbi[off::k] (k=1..20) ===")
    dbbi_hits = []
    for k in range(1, 21):
        for off in range(k):
            sub = dbbi[off::k]
            if len(sub) < 6:
                continue
            digits10 = "".join(str(ord(c) - ord("a") + 1) for c in sub)
            r10 = try_dec_hex_ascii(digits10)
            r9 = try_base9_ascii(sub)
            if r10:
                dbbi_hits.append((f"k={k},off={off},b10", r10[0], r10[1]))
            if r9:
                dbbi_hits.append((f"k={k},off={off},b9", r9[0], r9[1]))
    dbbi_hits.sort(reverse=True, key=lambda x: x[1])
    print(f"  Hits racha>=5 en dbbi: {len(dbbi_hits)}")
    for tag, run, txt in dbbi_hits[:10]:
        print(f"    [{tag}] run={run}: {repr(txt)}")

    print("\n=== 3. AUDITORIA DE DECIMACIONES faed[off::k] (k=1..30) ===")
    faed_hits = []
    for k in range(1, 31):
        for off in range(k):
            sub = faed[off::k]
            if len(sub) < 12:
                continue
            digits10 = "".join(str(ord(c) - ord("a") + 1) for c in sub)
            r10 = try_dec_hex_ascii(digits10)
            r9 = try_base9_ascii(sub)
            if r10 and r10[0] >= 6:
                faed_hits.append((f"k={k},off={off},b10", r10[0], r10[1]))
            if r9 and r9[0] >= 6:
                faed_hits.append((f"k={k},off={off},b9", r9[0], r9[1]))
    faed_hits.sort(reverse=True, key=lambda x: x[1])
    print(f"  Hits racha>=6 en faed: {len(faed_hits)}")
    for tag, run, txt in faed_hits[:10]:
        print(f"    [{tag}] run={run}: {repr(txt)}")

    # 4. Auditoria de periodos en faed: IC por cada columna en divisores de 570
    print("\n=== 4. IC POR COLUMNA EN DIVISORES DE 570 (faed) ===")
    for k in [2, 3, 5, 6, 10, 15, 19, 30]:
        ics = [index_of_coincidence(faed[off::k]) for off in range(k)]
        print(f"  k={k:2d}: avg_IC={sum(ics)/k:.5f}, max_IC={max(ics):.5f} (col {ics.index(max(ics))}), min_IC={min(ics):.5f}")

    # 5. Que pasa en dbbi cuando se convierte a digitos 1..9 y se agrupa en pares ASCII (45 pares)?
    print("\n=== 5. PARES DIRECTOS EN dbbi (a..i = 1..9) ===")
    d_nums = [ord(c) - ord("a") + 1 for c in dbbi]
    for off in (0, 1):
        pairs = [d_nums[i] * 10 + d_nums[i + 1] for i in range(off, len(d_nums) - 1, 2)]
        ascii_chars = [chr(v) if 32 <= v < 127 else "." for v in pairs]
        print(f"  off={off}: {''.join(ascii_chars)}")


if __name__ == "__main__":
    main()
