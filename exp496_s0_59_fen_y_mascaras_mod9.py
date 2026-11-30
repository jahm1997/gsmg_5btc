#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 496 — Paso 1: Anatomía de los 59 chars entre las 5 'x' de s0,
alineamiento con FEN_59 (Fase 3) y máscaras deterministas Mod-9 (k in {0,1,2}).
Sin fuerza bruta ciega: mide estructura, IC, texto emergente y verifica con gsmg_oracle.py.
"""

import base64
import json
import os
import hashlib
from collections import Counter
from PIL import Image
import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]

M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
FEN59 = "B5KR/1r5B/6R1/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
assert len(DBBI) == 91
assert len(M91) == 91
assert len(FEN59) == 59

S0 = "".join(chr(((ord(DBBI[i]) - ord(M91[i])) % 26) + 97) for i in range(91))

# Palabras/marcadores objetivo para detectar señal
TARGET_WORDS = [
    "you", "won", "youwon", "desk", "quit", "fead", "faed", "word",
    "seeds", "quick", "guy", "vic", "voz", "rib", "pen", "fee", "hat",
    "joy", "hurt", "the", "and", "key", "half", "yin", "yang", "rab",
    "btc", "seed", "chess", "king", "queen", "board", "enter", "lord",
]

def ic(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    c = Counter(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))

def find_words(s: str):
    found = []
    for w in TARGET_WORDS:
        if len(w) >= 3 and w in s:
            found.append((w, s.index(w)))
    return sorted(found, key=lambda x: x[1])

def load_t13_colors():
    """Carga las 91 celdas del triangulo superior T13 del tablero 14x14 (puzzle.png)."""
    img = Image.open(os.path.join(BASE_DIR, "puzzle.png")).convert("RGB")
    w, h = img.size
    ox = (w - 14 * 70) // 2 if w >= 980 else 0
    oy = (h - 14 * 70) // 2 if h >= 980 else 0
    cw = 70 if w >= 980 else w // 14
    ch = 70 if h >= 980 else h // 14
    pxs = img.load()
    t13_vals = []
    for r in range(14):
        for c in range(14):
            if r + c < 13:  # triangulo superior T13 = 91 celdas
                px = pxs[ox + c * cw + cw // 2, oy + r * ch + ch // 2]
                if px == (0, 0, 0):
                    t13_vals.append(0)
                elif px in ((255, 255, 255), (254, 254, 254)):
                    t13_vals.append(1)
                else:
                    t13_vals.append(2)
    return t13_vals

def main():
    print("=== EXP 496: PASO 1 — s0 (5 bloques x = 59 chars) y MASCARAS MOD-9 ===")
    print(f"s0 (91): {S0}")
    print(f"IC(s0): {ic(S0):.5f}")

    x_pos = [i for i, ch in enumerate(S0) if ch == "x"]
    print(f"Posiciones de 'x' en s0: {x_pos}")
    parts = S0.split("x")
    print(f"Split por 'x' ({len(parts)} segmentos): {[(p, len(p)) for p in parts]}")

    # Los 5 bloques tras la primera 'x' (indices 1..5 del split)
    blocks_5 = parts[1:]
    s0_59 = "".join(blocks_5)
    print(f"5 bloques tras 'x' unidos ({len(s0_59)} chars): {s0_59}")
    print(f"FEN59 Fase 3 ({len(FEN59)} chars):           {FEN59}")

    # 1. Comparacion estructural s0_59 vs FEN59
    print("\n--- 1. Alineamiento s0_59 vs FEN59 ---")
    fen_delims = [i for i, ch in enumerate(FEN59) if ch in "/ "]
    print(f"Delimitadores FEN59 ('/' y ' ') ({len(fen_delims)}): {fen_delims}")
    # Resta/suma mod 26 en las 59 posiciones usando ord(FEN59[i]) % 26 y tolower
    diff_ord_mod26 = "".join(chr(((ord(s0_59[i]) - 97 - (ord(FEN59[i]) % 26)) % 26) + 97) for i in range(59))
    sum_ord_mod26 = "".join(chr(((ord(s0_59[i]) - 97 + (ord(FEN59[i]) % 26)) % 26) + 97) for i in range(59))
    # Solo letras de FEN59
    fen_letters = "".join(ch.lower() for ch in FEN59 if ch.isalpha())
    print(f"Letras puras en FEN59 ({len(fen_letters)}): {fen_letters}")
    print(f"(s0_59 - FEN59%26) mod26: {diff_ord_mod26} | IC={ic(diff_ord_mod26):.5f} | words={find_words(diff_ord_mod26)}")
    print(f"(s0_59 + FEN59%26) mod26: {sum_ord_mod26} | IC={ic(sum_ord_mod26):.5f} | words={find_words(sum_ord_mod26)}")

    # 2. Mascaras deterministas Mod-9 sobre las 91 posiciones
    print("\n--- 2. Mascaras Deterministas Mod-9 (k in {0,1,2}) sobre s0 (91 chars) ---")
    t13 = load_t13_colors()
    assert len(t13) == 91

    masks = {
        "k=0 (s0 puro)": [0] * 91,
        "k = M91 // 9": [(ord(M91[i]) - 97) // 9 for i in range(91)],
        "k = (25 - M91) // 9": [(25 - (ord(M91[i]) - 97)) // 9 for i in range(91)],
        "k = -(M91 // 9) mod 3": [(-(ord(M91[i]) - 97) // 9) % 3 for i in range(91)],
        "k = fila % 3": [(i // 13) % 3 for i in range(91)],
        "k = col % 3": [(i % 13) % 3 for i in range(91)],
        "k = (fila + col) % 3": [((i // 13) + (i % 13)) % 3 for i in range(91)],
        "k = 1 si col in {4,6,10} else 0": [1 if (i % 13) in (4, 6, 10) else 0 for i in range(91)],
        "k = 2 si col in {4,6,10} else 0": [2 if (i % 13) in (4, 6, 10) else 0 for i in range(91)],
        "k = T13 color (0=N,1=B,2=C)": t13,
        "k = dbbi_idx % 3": [(ord(DBBI[i]) - 97) % 3 for i in range(91)],
        "k = (M91_idx % 3)": [(ord(M91[i]) - 97) % 3 for i in range(91)],
    }

    candidates_for_oracle = []
    for name, ks in masks.items():
        # Variante A: (dbbi + 9*k - M91) mod 26
        out_plus = "".join(chr(((ord(DBBI[i]) - 97 + 9 * ks[i] - (ord(M91[i]) - 97)) % 26) + 97) for i in range(91))
        # Variante B: (dbbi - 9*k - M91) mod 26
        out_minus = "".join(chr(((ord(DBBI[i]) - 97 - 9 * ks[i] - (ord(M91[i]) - 97)) % 26) + 97) for i in range(91))
        for tag, out in [("+", out_plus), ("-", out_minus)]:
            val_ic = ic(out)
            w = find_words(out)
            if val_ic >= 0.048 or len(w) >= 2 or name == "k=0 (s0 puro)" or name == "k = M91 // 9":
                print(f"[{name} ({tag})] IC={val_ic:.5f} words={w}")
                print(f"   {out}")
            candidates_for_oracle.append(out)
            candidates_for_oracle.append(out.upper())

    # 3. Propiedad exacta: dbbi = P mod 9 vs dbbi = C mod 9
    # Si C = (P + M91) mod 26 y dbbi = C mod 9, entonces P = (dbbi + 9*k - M91) mod 26
    # Pero si C = P mod 9 y luego + M91? Veamos (dbbi - (M91 % 9)) mod 9
    s_mod9 = "".join(chr(((ord(DBBI[i]) - 97 - ((ord(M91[i]) - 97) % 9)) % 9) + 97) for i in range(91))
    print(f"\n(dbbi - (M91 % 9)) mod 9: {s_mod9} | IC={ic(s_mod9):.5f}")

    # 4. Prueba oracular de los outputs y bloques 59 contra los candados
    candidates_for_oracle.extend([
        s0_59, s0_59.upper(),
        "".join(blocks_5),
        " ".join(blocks_5),
        "/".join(blocks_5),
        diff_ord_mod26, sum_ord_mod26,
    ])
    candidates_for_oracle = list(dict.fromkeys(candidates_for_oracle))

    print(f"\n--- 3. Evaluacion Oracular ({len(candidates_for_oracle)} candidatos x 3 candados x 2 formatos x 2 MDs) ---")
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
    total_evals = 0
    for cand in candidates_for_oracle:
        pws = [
            ("raw", cand.encode()),
            ("sha256hex", hashlib.sha256(cand.encode()).hexdigest().encode()),
        ]
        for bname, bdata in blobs.items():
            for md in ("sha256", "md5"):
                for ptype, pw in pws:
                    total_evals += 1
                    res = gsmg_oracle.evaluar_candidato_aes(bdata, pw, md=md)
                    if res is not None:
                        hits += 1
                        print(f"[HIT!] {bname} | md={md} | {ptype} | cand={cand[:40]} | {res['tipo']}")
    print(f"Evaluacion oracular completada: {total_evals} pruebas -> {hits} hits.")

if __name__ == "__main__":
    main()
