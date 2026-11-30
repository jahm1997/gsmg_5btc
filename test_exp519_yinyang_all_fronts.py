#!/usr/bin/env python3
"""
Exp 519 (Objetivo: yinyang):
1) Analisis criptografico/esteganografico de puzzle.png:
   - Capa de subcelda (37 bits del conejo en 70x70, caja 13x14 = 182 bits = 26x7 bits)
   - Dualidad / XOR de mitades del tablero 14x14 (arriba^abajo, izq^der, tablero^rot180)
   - Geometria de puntos singulares: blanco aislado (5,14) vs #FEFEFE (8,5) vs 3 negros aislados
2) Barrido en oraculo AES (con control positivo) combinando:
   - Pares (yellowblueprimes, yinyang) bajo el mismo criterio
   - Derivaciones de los 37 bits de subcelda
   - Relacion (5,14) <-> (8,5)
   - Constante 0x5f3759df (1597463007)
"""

import base64
import hashlib
import json
import sys
import time
from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import gsmg_oracle


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def run_positive_controls():
    ct_p2 = load_ct("ct_phase2.txt")
    k_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, k_p2, md="sha256")
    assert res_p2 is not None, "Control positivo Phase 2 fallo"

    ct_p32 = load_ct("ct_phase32.txt")
    k_p32 = hashlib.sha256(
        b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    ).hexdigest().encode("ascii")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, k_p32, md="sha256")
    assert res_p32 is not None, "Control positivo Phase 3.2 fallo"
    print(f"[OK] Controles positivos verificados: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")


def extract_14x14_from_png():
    img = Image.open(BASE_DIR / "puzzle.png").convert("RGB")
    # Region 1047x1047 dividida en 14x14 (centros de cada celda)
    grid_color = []
    grid_bit = []
    for r in range(14):
        row_c = []
        row_b = []
        y = int((r + 0.5) * 1047 / 14)
        for c in range(14):
            x = int((c + 0.5) * 1047 / 14)
            rgb = img.getpixel((x, y))
            hx = "{:02x}{:02x}{:02x}".format(*rgb)
            row_c.append(hx)
            # Black (000000) or Blue (3f48cc) -> 1; White (ffffff), FEFEFE, Yellow (fff200) -> 0
            row_b.append(1 if hx in ("000000", "3f48cc") else 0)
        grid_color.append(row_c)
        grid_bit.append(row_b)
    return grid_color, grid_bit


def bits_to_ascii_variants(bitstr: str):
    out = {}
    for inv_name, bs in [("norm", bitstr), ("inv", "".join("1" if b == "0" else "0" for b in bitstr))]:
        for rev_name, s in [("fwd", bs), ("rev", bs[::-1])]:
            for width in (7, 8):
                chars = []
                for i in range(0, len(s) - width + 1, width):
                    val = int(s[i : i + width], 2)
                    chars.append(chr(val) if 32 <= val < 127 else ".")
                out[f"{inv_name}_{rev_name}_{width}b"] = "".join(chars)
    return out


def main():
    t0 = time.time()
    run_positive_controls()

    grid_color, grid_bit = extract_14x14_from_png()
    nido = json.loads((BASE_DIR / "nido_conejo_canonico.json").read_text(encoding="utf-8"))
    sub_bits = nido["bits"]  # 182 bits (13x14)
    sub_coords = nido["subceldas"]  # 37 coords
    filamajor = nido["filamajor"]

    # 1. Diagnostico esteganografico de los 182 bits (37 subceldas) y XOR de mitades 14x14
    sub_ascii = bits_to_ascii_variants(sub_bits)
    best_sub = max(sub_ascii.items(), key=lambda kv: sum(c.isalnum() for c in kv[1]))
    print(f"[DIAG 37-subceldas] len={len(sub_bits)}b, mejor ASCII={best_sub[0]} -> '{best_sub[1]}'")

    # XOR mitades del tablero 14x14
    xor_tb = [grid_bit[r][c] ^ grid_bit[13 - r][c] for r in range(7) for c in range(14)]
    xor_lr = [grid_bit[r][c] ^ grid_bit[r][13 - c] for r in range(14) for c in range(7)]
    xor_180 = [grid_bit[r][c] ^ grid_bit[13 - r][13 - c] for r in range(14) for c in range(14)]
    print(
        f"[DIAG XOR 14x14] top^bot={sum(xor_tb)}/98 | left^right={sum(xor_lr)}/98 | "
        f"rot180={sum(xor_180)}/196"
    )
    for name, arr in [("xor_tb", xor_tb), ("xor_lr", xor_lr), ("xor_180", xor_180)]:
        bs = "".join(str(x) for x in arr)
        v = bits_to_ascii_variants(bs)
        b_item = max(v.items(), key=lambda kv: sum(c.isalnum() for c in kv[1]))
        print(f"  {name} mejor ASCII ({b_item[0]}): '{b_item[1]}'")

    # 2. Construccion de candidatos de yinyang
    yy_tokens = set()

    # 2a. 37 subceldas
    yy_tokens.add("37")
    yy_tokens.add(sub_bits)
    yy_tokens.add(hex(int(sub_bits, 2))[2:])
    yy_tokens.add(str(int(sub_bits, 2)))
    yy_tokens.add("".join(f"{r}{c}" for r, c in sub_coords))
    yy_tokens.add("".join(str(x) for x in filamajor))
    row_counts = [sum(1 for r, _ in sub_coords if r == rr) for rr in range(30, 43)]
    yy_tokens.add("".join(str(x) for x in row_counts))

    # 2b. XORs de mitades del 14x14
    for arr in (xor_tb, xor_lr, xor_180):
        bs = "".join(str(x) for x in arr)
        yy_tokens.add(bs)
        yy_tokens.add(hex(int(bs, 2))[2:])
        yy_tokens.add(str(int(bs, 2)))

    # 2c. Geometria (5,14) blanco aislado <-> (8,5) #FEFEFE <-> 3 negros aislados (6,9),(7,10),(12,7)
    geom_vals = [
        "51485", "85514", "41374", "74413",
        "69102", "10269", "70103", "10370",
        "39", "3-9", "12", "90", "33", "948",
        "fefefe", "FEFEFE", "514", "85",
        "69710127", "589116",
    ]
    yy_tokens.update(geom_vals)

    # 2d. Conteos y mitades simetricas (yinyang)
    count_vals = [
        "8686", "86", "8685", "86851", "8586", "10191", "91101",
        "4145", "4541", "4442", "4244", "41454541", "44424244",
        "41454442", "1212", "159", "915", "15", "9",
        "16203154", "f73d92", "111101110011110110010010",
    ]
    yy_tokens.update(count_vals)

    # 2e. Constante 0x5f3759df
    quake_vals = ["5f3759df", "0x5f3759df", "5F3759DF", "1597463007"]
    yy_tokens.update(quake_vals)

    # 3. Pares (yellowblueprimes, yinyang) + Receta Cosmica
    ybp_cands = [
        "yellowblueprimes", "479484", "479485", "2476", "159", "915",
        "15", "9", "16203154", "f73d92", "23571113171923", "51923711131723",
    ]
    msl_cands = ["matrixsumlist", "6108766549978798108108736759668"]
    lwb_cands = ["lastwordsbeforearchichoice", "ciaobellao", "theoneandonly", "theone"]

    passphrases = set()
    # Directos yy
    for yy in yy_tokens:
        b = yy.encode("utf-8")
        passphrases.add(b)
        passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    # Combinados con receta (con y sin espacios)
    for ybp in ybp_cands:
        for msl in msl_cands:
            for lwb in lwb_cands:
                base1 = f"{ybp}{msl}{lwb}"
                for yy in yy_tokens:
                    for s in (base1 + yy, f"{ybp} {msl} {lwb} {yy}"):
                        b = s.encode("utf-8")
                        passphrases.add(b)
                        passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    cts = [
        ("salph_inner", load_ct("ct_salphaseion.txt")),
        ("p32_trailing", load_ct("ct_p32_trailing.txt")),
        ("cosmic", load_ct("ct_cosmic.txt")),
    ]

    print(
        f"Tokens yinyang: {len(yy_tokens)} | Passphrases unicas (raw+sha256): {len(passphrases)}"
    )

    evals = 0
    hits = []
    for pw in sorted(passphrases):
        for ct_name, ct_raw in cts:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    hits.append((ct_name, md, pw[:80], res))
                    print(f"[HIT] {ct_name} ({md}) pw={pw[:60]} -> {res}")

    elapsed = time.time() - t0
    print("=== RESULTADOS EXP 519 (YINYANG: SUBCELDAS, XOR MITADES, GEOMETRIA, 0x5f3759df) ===")
    print(f"Evaluaciones AES totales: {evals}")
    print(f"Hits reales: {len(hits)}")
    print(f"Tiempo: {elapsed:.2f}s")


if __name__ == "__main__":
    main()
