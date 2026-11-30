#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 499 — Paso 4:
1. Extrae los 149 digitos VIC exactos de ct_phase32.txt y evalua decodificaciones VIC
   con el tablero 2x14 (FUBCDORA.LETHINGKYMVPS.JQZXW) bajo todos los pares de straddles (45 pares)
   y rotaciones/lecturas por columnas de 14.
2. Evalua el residuo exacto '..JQZXW' (tras quitar fubcd, oracle, thingky, mvps) combinado
   con las cadenas emergentes de s0/dbbi y las piezas de ajedrez contra los 3 candados en gsmg_oracle.py.
"""

import base64
import hashlib
import itertools
import json
import os
import re
from collections import Counter
import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 1. Extraer texto completo de ct_phase32.txt
with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
    CT_P32_FULL = base64.b64decode(b"".join(f.read().split()))
PW_P32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode()
PT_P32 = gsmg_oracle.evaluar_candidato_aes(CT_P32_FULL, PW_P32)["pt"].decode("latin1")

# Extraer los 149 digitos VIC
m_digits = re.search(r"(\d{140,160})", PT_P32)
DIGITS_149 = m_digits.group(1) if m_digits else ""
VIC_ALPHA = "FUBCDORA.LETHINGKYMVPS.JQZXW"

def ic(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    c = Counter(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))

def vic_decode(digits: str, alpha28: str, e1: int, e2: int) -> str:
    """Decodifica flujo VIC con 2 escapes e1, e2 en 0..9."""
    if e1 == e2:
        return ""
    top_digits = [d for d in range(10) if d not in (e1, e2)]
    # Top row: 8 chars (0..7), Row e1: 10 chars (8..17), Row e2: 10 chars (18..27)
    top_map = {str(top_digits[i]): alpha28[i] for i in range(8)}
    row1_map = {str(i): alpha28[8 + i] for i in range(10)}
    row2_map = {str(i): alpha28[18 + i] for i in range(10)}

    out = []
    i = 0
    n = len(digits)
    while i < n:
        ch = digits[i]
        if ch == str(e1):
            if i + 1 < n:
                out.append(row1_map[digits[i + 1]])
                i += 2
            else:
                break
        elif ch == str(e2):
            if i + 1 < n:
                out.append(row2_map[digits[i + 1]])
                i += 2
            else:
                break
        else:
            out.append(top_map[ch])
            i += 1
    return "".join(out)

def main():
    print("=== EXP 499: PASO 4 — VIC 149 DIGITOS, TABLERO 2x14 Y RESIDUO ..JQZXW ===")
    print(f"DIGITS_149 (len={len(DIGITS_149)}): {DIGITS_149}")
    print(f"VIC_ALPHA  (len={len(VIC_ALPHA)}):  {VIC_ALPHA}")

    # Verificar control canonico e1=1, e2=4
    canon = vic_decode(DIGITS_149, VIC_ALPHA, 1, 4)
    print(f"Control canonico (1,4) len={len(canon)}: {canon[:60]}...")

    # 1. Probar los 45 pares de straddles (e1 < e2) sobre VIC_ALPHA y sobre lectura por columnas de 2x14
    # Lectura por columnas de 2x14:
    col_alpha = "".join(VIC_ALPHA[c] + VIC_ALPHA[14 + c] for c in range(14))
    # Alternativa: lectura espiral/serpiente de 2x14
    snake_alpha = VIC_ALPHA[:14] + VIC_ALPHA[14:][::-1]

    decoded_texts = []
    for aname, alpha in [("norm28", VIC_ALPHA), ("cols2x14", col_alpha), ("snake2x14", snake_alpha)]:
        for e1, e2 in itertools.combinations(range(10), 2):
            for order_pair in [(e1, e2), (e2, e1)]:
                txt = vic_decode(DIGITS_149, alpha, order_pair[0], order_pair[1])
                val_ic = ic(txt)
                if val_ic >= 0.055 and not (aname == "norm28" and order_pair == (1, 4)):
                    print(f"  [VIC {aname} straddle={order_pair}] len={len(txt)} IC={val_ic:.5f}: {txt[:70]}")
                decoded_texts.append(txt)

    # 2. Combinatoria del residuo '..JQZXW' + piezas de ajedrez + palabras de s0/dbbi
    cands = [
        "..JQZXW", ".JQZXW", "JQZXW", "..jqzxw", ".jqzxw", "jqzxw",
        "fubcdoraclethingkymvps", "FUBCDORACLETHINGKYMVPS",
        "fubcdoraclethingkymvpsjqzxw", "fubcdoraclethingkymvps..jqzxw",
        "fubcd", "oracle", "thingky", "mvps",
        "kingqueenmvpsjqzxw", "sadboard", "aswideasthefirstoneseen",
        "raisingthestakeswithoutextrachancesofwinning",
        "jqzxwyouwondesk", "youwondeskjqzxw", "vicjqzxw", "jqzxwvic",
        "jqzxwrab", "rabjqzxw", "jqzxwbtc", "btcjqzxw",
        "fubcdoracle", "thingkymvps",
        col_alpha, snake_alpha,
    ]
    # Agregar los decodificados VIC con mayor IC o longitudes notables (ej. 91)
    for t in decoded_texts:
        if len(t) in (56, 64, 70, 83, 91):
            cands.append(t)
            cands.append(t.lower())

    cands = list(dict.fromkeys(cands))
    print(f"\nEvaluando {len(cands)} candidatos en gsmg_oracle.py contra salph, p32 y cosmic...")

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
