#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 465 — Cruce directo: PARCIAL (yinyang) + ABIERTO (bruteforce, sietepiezas, dbbi, faed)
          + INGREDIENTE (ing3: lastwordsbeforearchichoice) + FUENTE (puzzle.png)

Objetivo:
1. Extraer la geometria exacta de puzzle.png (14x14: negro, blanco, azul, amarillo, #FEFEFE).
2. Cruzarla con dbbi (s0 y 6 segmentos), faed (570 chars, 436 tokens VIC, Bacon 5-bit) y
   lastwordsbeforearchichoice (ciaobellao, frases del Arquitecto) usando:
   - Cifrados clasicos (Vigenere, Beaufort, XOR, transposicion columnar/espiral)
   - Regla H8 (inversion de bits por byte y reversion de bytes)
   - Regla C5/C6/C15 (primos, zero-out, ancla #FEFEFE = 104 / paso 163)
3. Gate C7: buscar "yinyang" / "yingyang" / "ying yang" / "salvation" / texto ingles (IC > 0.060).
4. Oraculos AES: evaluar los candidatos derivados con gsmg_oracle.py contra
   ct_salphaseion.txt, ct_p32_trailing.txt y ct_cosmic.txt (SHA256 y MD5).
"""

import base64
import hashlib
import json
import os
import time
from collections import Counter
from PIL import Image
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 1. Cargar bloques y ciphertexts reales
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    bloques = json.load(f)

DBBI = bloques["dbbi"]  # 91
FAED = bloques["faed"]  # 570
ABBA1 = bloques["abba1"]  # 104

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
assert len(DBBI) == 91 and len(M91) == 91 and len(FAED) == 570

BLOBS = {}
for name, fname in [
    ("salph", "ct_salphaseion.txt"),
    ("p32", "ct_p32_trailing.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    with open(os.path.join(BASE_DIR, fname), "rb") as f:
        raw = f.read().strip()
        if not raw.startswith(b"Salted__"):
            raw = base64.b64decode(raw)
        BLOBS[name] = raw


# 2. Extraer FUENTE: puzzle.png (14x14)
def load_genesis_board():
    img = Image.open(os.path.join(BASE_DIR, "puzzle.png")).convert("RGB")
    w, _h = img.size
    cw, ch = w / 14.0, w / 14.0  # El tablero 14x14 ocupa el cuadrado superior w x w (1048x1048)
    grid = []
    counts = Counter()
    fefefe_pos = None
    for r in range(14):
        row = []
        for c in range(14):
            px = img.getpixel((int((c + 0.5) * cw), int((r + 0.5) * ch)))
            if px == (254, 254, 254):
                tag = "F"
                fefefe_pos = (r, c)
            elif px[0] < 40 and px[1] < 40 and px[2] < 40:
                tag = "K"  # black
            elif px[0] > 230 and px[1] > 230 and px[2] > 230:
                tag = "W"  # white
            elif px[2] > 180 and px[0] < 100:
                tag = "B"  # blue
            else:
                tag = "Y"  # yellow
            row.append(tag)
            counts[tag] += 1
        grid.append(row)
    return grid, counts, fefefe_pos


def ccw_spiral_coords(n=14):
    coords = []
    top, bottom, left, right = 0, n - 1, 0, n - 1
    while top <= bottom and left <= right:
        for r in range(top, bottom + 1):
            coords.append((r, left))
        left += 1
        for c in range(left, right + 1):
            coords.append((bottom, c))
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                coords.append((r, right))
            right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                coords.append((top, c))
            top += 1
    return coords


def index_of_coincidence(text: str) -> float:
    letters = [c for c in text.lower() if "a" <= c <= "z"]
    n = len(letters)
    if n < 2:
        return 0.0
    freq = Counter(letters)
    return sum(v * (v - 1) for v in freq.values()) / (n * (n - 1))


def rev_bits_byte(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)


def h8_transform(data: bytes) -> bytes:
    """Regla H8: invertir bits dentro de cada byte y revertir orden de bytes."""
    return bytes(rev_bits_byte(b) for b in data)[::-1]


def vigenere(text: str, key: str, decrypt=True) -> str:
    res = []
    k = [ord(c) - 97 for c in key.lower() if "a" <= c <= "z"]
    if not k:
        return text
    ki = 0
    for c in text.lower():
        if "a" <= c <= "z":
            x = ord(c) - 97
            s = k[ki % len(k)]
            y = (x - s) % 26 if decrypt else (x + s) % 26
            res.append(chr(y + 97))
            ki += 1
        else:
            res.append(c)
    return "".join(res)


def beaufort(text: str, key: str) -> str:
    res = []
    k = [ord(c) - 97 for c in key.lower() if "a" <= c <= "z"]
    if not k:
        return text
    ki = 0
    for c in text.lower():
        if "a" <= c <= "z":
            x = ord(c) - 97
            s = k[ki % len(k)]
            y = (s - x) % 26
            res.append(chr(y + 97))
            ki += 1
        else:
            res.append(c)
    return "".join(res)


GATE_KEYWORDS = (
    "yinyang",
    "yingyang",
    "ying yang",
    "yin yang",
    "salvation",
    "privatekey",
    "private key",
    "bitcoin",
    "thepassword",
    "passwordis",
)


def check_text_gate(label: str, text: str, hits: list):
    low = text.lower()
    for kw in GATE_KEYWORDS:
        if kw in low:
            hits.append((label, f"KEYWORD:{kw}", text[:120]))
            return
    ic = index_of_coincidence(low)
    distinct = len(set(c for c in low if "a" <= c <= "z"))
    if len(low) >= 40 and distinct >= 14 and ic >= 0.060:
        hits.append((label, f"HIGH_IC:{ic:.4f}", text[:120]))


def main():
    t0 = time.time()
    grid, counts, fefefe_pos = load_genesis_board()
    spiral = ccw_spiral_coords(14)
    spiral_tags = [grid[r][c] for r, c in spiral]
    row_tags = [grid[r][c] for r in range(14) for c in range(14)]

    print(f"[FUENTE] puzzle.png 14x14 -> {dict(counts)}, #FEFEFE={fefefe_pos}")
    fefefe_spiral_idx = spiral.index(fefefe_pos) if fefefe_pos in spiral else -1
    print(f"[FUENTE] #FEFEFE spiral_idx={fefefe_spiral_idx}")

    # Mascaras del tablero
    mask_bits_spiral = [1 if t in ("K", "B") else 0 for t in spiral_tags]
    mask_color_spiral = [1 if t in ("B", "Y") else 0 for t in spiral_tags]
    mask_bits_row = [1 if t in ("K", "B") else 0 for t in row_tags]
    mask_color_row = [1 if t in ("B", "Y") else 0 for t in row_tags]

    # Abierto: dbbi -> s0 y 6 segmentos
    s0 = "".join(chr(((ord(DBBI[i]) - ord(M91[i])) % 26) + 97) for i in range(91))
    s0_segs = s0.split("x")
    s0_clean = s0.replace("x", "")

    # Abierto: faed -> VIC 436 tokens & Bacon 5-bit
    faed_19 = "".join(str(ord(c) - 96) for c in FAED)
    vic_tokens = []
    i = 0
    while i < len(faed_19):
        if faed_19[i] in ("7", "9") and i + 1 < len(faed_19):
            vic_tokens.append(faed_19[i : i + 2])
            i += 2
        else:
            vic_tokens.append(faed_19[i])
            i += 1
    top_map = {"1": "i", "2": "t", "3": "a", "4": "n", "5": "e", "6": "o", "8": "s"}
    vic_estonia_raw = "".join(top_map.get(t, "_") for t in vic_tokens)

    # Ingrediente 3 + claves derivadas
    ing3_keys = [
        "ciaobellao",
        "lastwordsbeforearchichoice",
        "theproblemischoice",
        "worthhundredfourty",
        "therearetwodoors",
        "oneforonefourforone",
        "thematrixhasyou",
        "thispassword",
        "enter",
        "shabef",
        "anstoo",
        "hashthetext",
        "yinyang",
        "yingyang",
        "youwonquitfeaddeskseeds",
        "youwon",
    ]

    # Pruebas de Gate C7 (texto clasico + H8 + mascaras de fuente)
    text_hits = []
    derived_strings = set()

    # A. Cruce clasico: ing3_keys sobre s0, dbbi, faed, s0_clean
    targets = {
        "dbbi": DBBI,
        "s0": s0,
        "s0_clean": s0_clean,
        "faed": FAED,
    }
    for tname, tval in targets.items():
        for k in ing3_keys:
            for mode_name, fn in (
                ("vig_dec", lambda s, key: vigenere(s, key, True)),
                ("vig_enc", lambda s, key: vigenere(s, key, False)),
                ("beau", beaufort),
            ):
                out = fn(tval, k)
                check_text_gate(f"{tname}:{mode_name}:{k}", out, text_hits)
                check_text_gate(f"{tname}:{mode_name}:{k}:rev", out[::-1], text_hits)
                derived_strings.add(out)

    # B. Mascaras de puzzle.png aplicadas a faed (570) y dbbi (91)
    for mname, mask in (
        ("spiral_kb", mask_bits_spiral),
        ("spiral_by", mask_color_spiral),
        ("row_kb", mask_bits_row),
        ("row_by", mask_color_row),
    ):
        # Seleccionar caracteres donde mask == 1 o mask == 0
        sel_faed_1 = "".join(FAED[j] for j in range(len(FAED)) if mask[j % 196] == 1)
        sel_faed_0 = "".join(FAED[j] for j in range(len(FAED)) if mask[j % 196] == 0)
        sel_dbbi_1 = "".join(DBBI[j] for j in range(len(DBBI)) if mask[j % 196] == 1)
        sel_s0_1 = "".join(s0[j] for j in range(len(s0)) if mask[j % 196] == 1)
        for sname, sval in (
            (f"faed_{mname}_1", sel_faed_1),
            (f"faed_{mname}_0", sel_faed_0),
            (f"dbbi_{mname}_1", sel_dbbi_1),
            (f"s0_{mname}_1", sel_s0_1),
        ):
            derived_strings.add(sval)
            check_text_gate(sname, sval, text_hits)
            for k in ("ciaobellao", "thispassword", "thematrixhasyou", "yinyang"):
                check_text_gate(f"{sname}:vig:{k}", vigenere(sval, k, True), text_hits)
                check_text_gate(f"{sname}:beau:{k}", beaufort(sval, k), text_hits)

        # Bits ASCII de dbbi/faed XOR con mask o invertidos por H8
        for label, s in (("dbbi", DBBI), ("s0", s0), ("faed", FAED)):
            b_orig = s.encode("ascii")
            b_h8 = h8_transform(b_orig)
            for tag, bdata in ((f"{label}_h8", b_h8),):
                txt = bdata.decode("latin1")
                check_text_gate(tag, txt, text_hits)

    # C. Candidatos AES combinando Parcial + Abierto + Ingrediente + Fuente
    aes_cands: set[bytes] = set()

    def add_cand(b: bytes, also_h8=True):
        aes_cands.add(b)
        aes_cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))
        aes_cands.add(hashlib.sha256(b).digest())
        if also_h8 and len(b) <= 128:
            hb = h8_transform(b)
            aes_cands.add(hb)
            aes_cands.add(hashlib.sha256(hb).hexdigest().encode("ascii"))

    # Piezas base de cada categoria
    fuente_vals = [
        "479484",
        "484479",
        "963",
        "6108766549978798108108736759668",
        "104",
        "163",
        "74",
        "8686",
        "86851591",
        "140",
        "bhgfceebabbbbgaebhhffcci",
    ]
    ing3_vals = [
        "ciaobellao",
        "lastwordsbeforearchichoice",
        "worthhundredfourtyoftheinvestmentciaobellao",
    ]
    abierto_vals = [
        "enter",
        "thispassword",
        "shabef",
        "anstoo",
        "shabefanstoo",
        "ourfirsthintisyourlastcommand",
        "89727c5938f70022a91146b73262d9f81fb2a8b1a97827d03f8c2a53c981920c",  # sha256(puzzle.png text)? check
        "youwonquitfeaddeskseeds",
        "youwonquitfaeddeskseeds",
        s0,
        s0_clean,
        "".join(s0_segs),
        "btc",
        "BTC",
    ] + s0_segs

    parcial_vals = [
        "yinyang",
        "yingyang",
        "ying yang",
        "yin yang",
        "0",
        "1",
        "firstorzero",
        "first",
        "zero",
        "127",
    ]

    # Combinaciones cruzadas 2 a 2 y 3 a 3 acotadas
    for f_v in fuente_vals:
        for i_v in ing3_vals:
            for p_v in ("yinyang", "yingyang", "0", "104", "127", ""):
                for sep in ("", " ", ":"):
                    parts = [x for x in (f_v, i_v, p_v) if x]
                    add_cand(sep.join(parts).encode("utf-8"), also_h8=False)
                    parts_rev = [x for x in (p_v, i_v, f_v) if x]
                    add_cand(sep.join(parts_rev).encode("utf-8"), also_h8=False)

    # Receta de 4 ingredientes con variaciones de fuente + ing3 + parcial
    for f1 in ("479484", "963", "479", "484", "yellowblueprimes", "bhgfceebabbbbgaebhhffcci"):
        for f2 in ("6108766549978798108108736759668", "matrixsumlist", "101"):
            for i3 in ("ciaobellao", "lastwordsbeforearchichoice"):
                for p4 in ("yinyang", "yingyang", "btc", "BTC", "youwonquitfeaddeskseeds", "0", "104", "127"):
                    add_cand(f"{f1}{f2}{i3}{p4}".encode("utf-8"), also_h8=False)
                    add_cand(f"{f1} {f2} {i3} {p4}".encode("utf-8"), also_h8=False)

    # Combinaciones de abierto (s0_segs / enter / thispassword) + fuente + ing3
    for a_v in abierto_vals:
        add_cand(a_v.encode("utf-8"))
        for i_v in ("ciaobellao", "thispassword", "enter"):
            add_cand(f"{a_v}{i_v}".encode("utf-8"), also_h8=False)
            add_cand(f"{i_v}{a_v}".encode("utf-8"), also_h8=False)

    # Agregar salidas de texto derivadas (solo hash para no inflar)
    for ds in derived_strings:
        b = ds.encode("utf-8")
        aes_cands.add(b)
        aes_cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    print(f"[GATE C7] Pruebas de texto terminadas. Hits: {len(text_hits)}")
    for lbl, kind, prev in text_hits[:20]:
        print(f"  -> {lbl} [{kind}]: {prev}")

    print(f"[ORACULOS AES] Evaluando {len(aes_cands)} candidatos unicos sobre 3 blobs x 2 MDs...")
    aes_hits = []
    for cand in aes_cands:
        for bname, braw in BLOBS.items():
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(braw, cand, md=md)
                if res is not None:
                    aes_hits.append((bname, md, cand[:80], res))
                    print(f"  [HIT!] blob={bname} md={md} cand={cand[:60]} -> {res['tipo']}")

    elapsed = time.time() - t0
    print(f"[RESUMEN EXP 465] Tiempo: {elapsed:.2f}s | TextHits: {len(text_hits)} | AESHits: {len(aes_hits)}")


if __name__ == "__main__":
    main()
