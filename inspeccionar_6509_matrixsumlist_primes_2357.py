#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 644: Inspección de la conexión #6509 (matrixsumlist <-> primos {2,3,5,7} <-> zeroed out #8000),
estructura completa de Fase 2 (Partes 5-7) y evaluación en gsmg_oracle.py.
"""
from __future__ import annotations

import hashlib
import itertools
import time
from pathlib import Path

from gsmg_oracle import (
    cargar_4_candados,
    decrypt_aes_cbc,
    evaluar_candidato_aes,
    openssl_kdf,
    unpad_pkcs7,
)

BASE_DIR = Path(__file__).resolve().parent

# Transcripción exacta de Naddiseo (14x14):
# '1'=Black (K=86), '0'=White (W=85) + #FEFEFE en (7,4) (F=1), 'b'=Blue (B=15), 'y'=Yellow (Y=9)
NADDISEO_GRID = [
    "00110b0010110y",
    "11b1001110b011",
    "1101110b001001",
    "0110b000011101",
    "0b1000110y0110",
    "100110y010y011",
    "100b1100010y00",
    "b11000000010y0",
    "00011b0111110b",
    "11b111y0110001",
    "1101000y011011",
    "11110010b01100",
    "0b0111010y0110",
    "01b0110110b011",
]

CANON_ROWS = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
CANON_COLS = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
CANON_MSL = "6108766549978798108108736759668"
PRIMES_2357 = {2, 3, 5, 7}


def check_positive_controls() -> list[str]:
    import base64

    out = []
    controls = [
        ("ct_phase2.txt", "causality", 648),
        (
            "ct_phase32.txt",
            "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
            447,
        ),
    ]
    for fname, pw, exp_r in controls:
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = hashlib.sha256(pw.encode("utf-8")).hexdigest().encode("ascii")
        res = evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r
        out.append(f"  [PASS] {fname}: {res['tipo']} racha={res['racha']}")
    return out


def block1_phase2_parts_5_6_7() -> str:
    lines = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8").splitlines()
    # Extract key sections explaining hosting (623-638) and Parts 5, 6, 7 (890-1075)
    part_a = "\n".join(lines[622:638])
    part_b = "\n".join(lines[890:1075])
    out = [
        "=== BLOQUE 1: CÓMO SE OBTENÍAN LAS PARTES 5, 6 Y 7 EN FASE 2 ===",
        "Resumen verificado en hj_docs_WALKTHROUGH.md:",
        "- `ct_phase2.txt` (648 B, descifrado con sha256('causality')) SOLO contiene las Partes 2, 3, 4",
        "  y la ecuación `# X 2 S H 4 Y 0 Q B 15 #`, terminando en `Ok kid, on the highway, let put it in the worst gear.`",
        "- Las Partes 5 (`11110`), 6 (`0x736B6E61...`) y 7 (`B5KR/1r5B/...`) estaban ya en texto plano",
        "  en la página web de Fase 2 (`gsmg.io/choiceisanillusion...`, junto al blob `phase2.txt`).",
        "",
        "--- Extracto hj_docs_WALKTHROUGH.md (L623-L638) ---",
        part_a,
        "",
        "--- Extracto hj_docs_WALKTHROUGH.md (L891-L1075) ---",
        part_b,
    ]
    return "\n".join(out)


def grid_sums(weights: dict[str, int], zero_fefefe: bool = False) -> tuple[list[int], list[int]]:
    rows = []
    cols = [0] * 14
    for r in range(14):
        rs = 0
        for c in range(14):
            ch = NADDISEO_GRID[r][c]
            if zero_fefefe and r == 7 and c == 4:
                v = 0
            else:
                v = weights[ch]
            rs += v
            cols[c] += v
        rows.append(rs)
    return rows, cols


def block2_matrixsumlist_primes() -> tuple[str, list[tuple[str, str, str]]]:
    # Verify grid counts and canonical sums
    counts = {"1": 0, "0": 0, "b": 0, "y": 0}
    for r in range(14):
        for c in range(14):
            counts[NADDISEO_GRID[r][c]] += 1
    assert counts == {"1": 86, "0": 86, "b": 15, "y": 9}
    assert NADDISEO_GRID[7][4] == "0"
    r0, c0 = grid_sums({"1": 1, "b": 1, "0": 0, "y": 0})
    assert r0 == CANON_ROWS and c0 == CANON_COLS

    out = [
        "=== BLOQUE 2: INSPECCIÓN DE matrixsumlist + PRIMOS {2,3,5,7} + ZEROED OUT ===",
        f"Verificación matriz 14x14: K={counts['1']}, W={counts['0']-1}, F=1 en (7,4), B={counts['b']}, Y={counts['y']}",
        f"Filas canónicas: {CANON_ROWS} -> {''.join(map(str, CANON_ROWS))}",
        f"Cols canónicas : {CANON_COLS} -> {''.join(map(str, CANON_COLS))}",
        "",
        "--- 2.1 Filtrado y Zero-Out por {2, 3, 5, 7} sobre matrixsumlist ---",
    ]

    # Collect (label, rows_str_plus_cols_str, variant_type)
    # variant_type in {"msl_like", "yb_like", "generic"}
    candidates: list[tuple[str, str, str]] = []

    def add_cand(label: str, s: str, vtype: str = "generic"):
        candidates.append((label, s, vtype))

    # A) Zero-out composites -> '0' (keep primes {3,5,7}) vs delete composites
    r_p_zero = [x if x in PRIMES_2357 else 0 for x in CANON_ROWS]
    c_p_zero = [x if x in PRIMES_2357 else 0 for x in CANON_COLS]
    r_p_del = [x for x in CANON_ROWS if x in PRIMES_2357]
    c_p_del = [x for x in CANON_COLS if x in PRIMES_2357]

    r_c_zero = [0 if x in PRIMES_2357 else x for x in CANON_ROWS]
    c_c_zero = [0 if x in PRIMES_2357 else x for x in CANON_COLS]
    r_c_del = [x for x in CANON_ROWS if x not in PRIMES_2357]
    c_c_del = [x for x in CANON_COLS if x not in PRIMES_2357]

    s_p_zero = "".join(map(str, r_p_zero)) + "".join(map(str, c_p_zero))
    s_p_del = "".join(map(str, r_p_del)) + "".join(map(str, c_p_del))
    s_c_zero = "".join(map(str, r_c_zero)) + "".join(map(str, c_c_zero))
    s_c_del = "".join(map(str, r_c_del)) + "".join(map(str, c_c_del))

    out.append(f"Solo primos (comp->0) : filas={r_p_zero} | cols={c_p_zero} | concat={s_p_zero}")
    out.append(f"Solo primos (sin comp): filas={r_p_del} | cols={c_p_del} | concat={s_p_del} | sum={sum(r_p_del)+sum(c_p_del)}")
    out.append(f"Solo comp (primos->0) : filas={r_c_zero} | cols={c_c_zero} | concat={s_c_zero}")
    out.append(f"Solo comp (sin primos): filas={r_c_del} | cols={c_c_del} | concat={s_c_del} | sum={sum(r_c_del)+sum(c_c_del)}")

    add_cand("msl_primes_zero", s_p_zero, "msl_like")
    add_cand("msl_primes_del", s_p_del, "msl_like")
    add_cand("msl_comp_zero", s_c_zero, "msl_like")
    add_cand("msl_comp_del", s_c_del, "msl_like")
    add_cand("msl_primes_del_rev", "".join(map(str, c_p_del)) + "".join(map(str, r_p_del)), "msl_like")
    add_cand("msl_primes_sum", str(sum(r_p_del) + sum(c_p_del)), "generic")

    # Digit-level extraction from CANON_MSL
    p_digits = "".join(ch for ch in CANON_MSL if int(ch) in PRIMES_2357)
    c_digits = "".join(ch for ch in CANON_MSL if int(ch) not in PRIMES_2357)
    p_digits_zero = "".join(ch if int(ch) in PRIMES_2357 else "0" for ch in CANON_MSL)
    c_digits_zero = "".join("0" if int(ch) in PRIMES_2357 else ch for ch in CANON_MSL)
    out.append(f"Dígitos primos de MSL : {p_digits} (sum={sum(int(x) for x in p_digits)}) | comp->0: {p_digits_zero}")
    out.append(f"Dígitos comp de MSL   : {c_digits} (sum={sum(int(x) for x in c_digits)}) | prim->0: {c_digits_zero}")
    add_cand("msl_p_digits", p_digits, "msl_like")
    add_cand("msl_c_digits", c_digits, "msl_like")
    add_cand("msl_p_digits_zero", p_digits_zero, "msl_like")
    add_cand("msl_c_digits_zero", c_digits_zero, "msl_like")

    # Prime-indexed rows & columns (1-based: 2,3,5,7,11,13 -> 0-based: 1,2,4,6,10,12; and 0-based: 2,3,5,7,11,13)
    for mode_name, idxs in [("idx_1based", [1, 2, 4, 6, 10, 12]), ("idx_0based", [2, 3, 5, 7, 11, 13])]:
        ri = [CANON_ROWS[i] for i in idxs]
        ci = [CANON_COLS[i] for i in idxs]
        s_all = "".join(map(str, ri)) + "".join(map(str, ci))
        s_rz = "".join(str(CANON_ROWS[i] if i in idxs else 0) for i in range(14)) + "".join(
            str(CANON_COLS[i] if i in idxs else 0) for i in range(14)
        )
        ri_p = [x for x in ri if x in PRIMES_2357]
        ci_p = [x for x in ci if x in PRIMES_2357]
        s_ip = "".join(map(str, ri_p)) + "".join(map(str, ci_p))
        out.append(f"Índices primos ({mode_name}): filas={ri}, cols={ci} -> {s_all} | zero_out={s_rz} | solo_primos={s_ip}")
        add_cand(f"{mode_name}_all", s_all, "msl_like")
        add_cand(f"{mode_name}_zero", s_rz, "msl_like")
        add_cand(f"{mode_name}_only_primes", s_ip, "msl_like")

    # B) 12 ordered pairs (w_Y, w_B) from {2,3,5,7}
    out.append("")
    out.append("--- 2.2A 12 parejas ordenadas (w_Y, w_B) en {2,3,5,7} ---")
    out.append("Mode           | (wY,wB) | RowSums (14)                          | ColSums (14)                          | Concat (Rows+Cols)")
    for black_w in [0, 1]:
        mode_lbl = "SoloColor(K=0)" if black_w == 0 else "ConK=1,W=0    "
        vtype = "yb_like" if black_w == 0 else "msl_like"
        for wY, wB in itertools.permutations([2, 3, 5, 7], 2):
            rs, cs = grid_sums({"1": black_w, "0": 0, "y": wY, "b": wB})
            cat_rc = "".join(map(str, rs)) + "".join(map(str, cs))
            cat_cr = "".join(map(str, cs)) + "".join(map(str, rs))
            out.append(f"{mode_lbl} | ({wY},{wB})   | {str(rs):<37} | {str(cs):<37} | {cat_rc}")
            add_cand(f"pair_{mode_lbl.strip()}_{wY}_{wB}_rc", cat_rc, vtype)
            add_cand(f"pair_{mode_lbl.strip()}_{wY}_{wB}_cr", cat_cr, vtype)

    # C) 24 permutations of {2,3,5,7} assigned to (W, K, Y, B)
    out.append("")
    out.append("--- 2.2B 24 permutaciones (W, K, Y, B) = perm({2,3,5,7}) ---")
    out.append("FEFEFE | (W,K,Y,B) | RowSums                                      | ColSums                                      | Concat (Rows+Cols)")
    for zero_f in [False, True]:
        flbl = "F=0   " if zero_f else "F=W   "
        for perm in itertools.permutations([2, 3, 5, 7]):
            wW, wK, wY, wB = perm
            rs, cs = grid_sums({"0": wW, "1": wK, "y": wY, "b": wB}, zero_fefefe=zero_f)
            cat_rc = "".join(map(str, rs)) + "".join(map(str, cs))
            cat_cr = "".join(map(str, cs)) + "".join(map(str, rs))
            out.append(f"{flbl} | {perm} | {str(rs):<44} | {str(cs):<44} | {cat_rc}")
            add_cand(f"perm_{flbl.strip()}_{wW}{wK}{wY}{wB}_rc", cat_rc, "msl_like")
            add_cand(f"perm_{flbl.strip()}_{wW}{wK}{wY}{wB}_cr", cat_cr, "msl_like")

    return "\n".join(out), candidates


def block3_oracle_eval(candidates: list[tuple[str, str, str]]) -> str:
    pos = check_positive_controls()
    candados = cargar_4_candados(BASE_DIR)

    # Build unique key pool:
    # 1. Direct strings (raw, sha256, dsha256)
    # 2. #8446 recipe combinations:
    #    matrixsumlist + yellowblueprimes + ciaobellao/lastwordsbeforearchichoice (+ optional yinyang/thispassword/enter)
    key_map: dict[str, str] = {}

    def reg(label: str, raw_s: str):
        for kind, val in [
            ("raw", raw_s),
            ("sha256", hashlib.sha256(raw_s.encode("utf-8")).hexdigest()),
            ("dsha256", hashlib.sha256(hashlib.sha256(raw_s.encode("utf-8")).hexdigest().encode("utf-8")).hexdigest()),
        ]:
            key_map.setdefault(val, f"{label}[{kind}]")

    anchors_ciao = ["ciaobellao", "lastwordsbeforearchichoice"]
    extras = ["", "yinyang", "thispassword", "enter"]
    yb_canon = ["479484", "484479", "2357"]

    for lbl, s, vtype in candidates:
        reg(lbl, s)
        if vtype == "yb_like":
            for ciao in anchors_ciao:
                for ext in extras:
                    reg(f"8446_{lbl}_{ciao}_{ext}", f"{CANON_MSL}{s}{ciao}{ext}")
                    reg(f"8446rev_{lbl}_{ciao}_{ext}", f"{s}{CANON_MSL}{ciao}{ext}")
        elif vtype == "msl_like":
            for yb in yb_canon:
                for ciao in anchors_ciao:
                    for ext in extras:
                        reg(f"8446_{lbl}_yb{yb}_{ciao}_{ext}", f"{s}{yb}{ciao}{ext}")

    unique_keys = list(key_map.keys())
    evals = 0
    valid_paddings = 0
    hits = []
    interesting = []

    for cname, raw_blob in candados.items():
        salt = raw_blob[8:16]
        ct = raw_blob[16:]
        for key_str in unique_keys:
            key_bytes = key_str.encode("utf-8")
            for md in ("sha256", "md5"):
                evals += 1
                k, iv = openssl_kdf(key_bytes, salt, md=md)
                pt_raw = decrypt_aes_cbc(ct, k, iv)
                pt = unpad_pkcs7(pt_raw)
                if pt is not None:
                    valid_paddings += 1
                    res = evaluar_candidato_aes(raw_blob, key_bytes, md=md)
                    if res is not None:
                        hits.append((cname, md, key_map[key_str], res))
                    elif len(pt) <= 128:
                        interesting.append((cname, md, key_map[key_str], len(pt), pt[:24].hex()))

    out = [
        "=== BLOQUE 3: CRUCE EN gsmg_oracle.py ===",
        "Controles positivos:",
        *pos,
        f"- Candidatos base generados: {len(candidates)}",
        f"- Claves únicas evaluadas (directas + receta #8446, raw/sha256/dsha256): {len(unique_keys):,}",
        f"- Evaluaciones totales (4 candados × 2 KDFs): {evals:,}",
        f"- Paddings PKCS#7 válidos: {valid_paddings} (esperado por azar ~{evals / 256:.1f})",
        f"- Hits del Oráculo: {len(hits)}",
    ]
    if hits:
        for h in hits:
            out.append(f"  [HIT] {h}")
    if interesting:
        out.append(f"- Muestra de paddings cortos (<=128B, máx 10 de {len(interesting)}):")
        for item in interesting[:10]:
            out.append(f"  {item}")
    return "\n".join(out)


def main():
    t0 = time.perf_counter()
    b1 = block1_phase2_parts_5_6_7()
    b2, cands = block2_matrixsumlist_primes()
    b3 = block3_oracle_eval(cands)

    full = "\n\n".join([b1, b2, b3, f"(Completado en {time.perf_counter() - t0:.2f}s)"])
    out_md = BASE_DIR / "INSPECCION_6509_MATRIXSUMLIST_PRIMES_2357.md"
    out_md.write_text(full, encoding="utf-8")

    # Print all 3 blocks cleanly to stdout
    print(full)
    print(f"\n[OK] Escrito {out_md} ({len(full):,} chars)")


if __name__ == "__main__":
    main()
