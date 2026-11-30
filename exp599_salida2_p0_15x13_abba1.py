import sys
import os
import json
import math
import base64
import hashlib
import random
from collections import Counter

sys.path.insert(0, r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_b64_ct(filename):
    with open(os.path.join(BASE_DIR, filename), "rb") as f:
        return base64.b64decode(b"".join(f.read().split()))

def calc_ic(seq):
    n = len(seq)
    if n < 2:
        return 0.0
    counts = Counter(seq)
    return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))

def pearson_r(xs, ys):
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den_x = math.sqrt(sum((x - mx) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - my) ** 2 for y in ys))
    if den_x == 0 or den_y == 0:
        return 0.0
    return num / (den_x * den_y)

def eval_candidate_all_targets(name, s, targets, hit_log, tested_counter):
    variants = []
    if isinstance(s, str):
        variants.append((f"{name}|raw", s.encode("utf-8", errors="ignore")))
        variants.append((f"{name}|raw_nl", (s + "\n").encode("utf-8", errors="ignore")))
        variants.append((f"{name}|sha256hex", hashlib.sha256(s.encode("utf-8", errors="ignore")).hexdigest().encode()))
        variants.append((f"{name}|sha256hex_nl", hashlib.sha256((s + "\n").encode("utf-8", errors="ignore")).hexdigest().encode()))
        # shabef sandwich: sha256(s) -> + s -> sha256
        h1 = hashlib.sha256(s.encode("utf-8", errors="ignore")).hexdigest()
        variants.append((f"{name}|shabef_sand", hashlib.sha256((h1 + s).encode("utf-8", errors="ignore")).hexdigest().encode()))
    else:
        variants.append((f"{name}|bytes", s))
        variants.append((f"{name}|sha256hex", hashlib.sha256(s).hexdigest().encode()))

    for vname, pw_bytes in variants:
        for tname, ct_raw in targets.items():
            tested_counter[0] += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw_bytes, md="sha256")
            if res is not None:
                hit_log.append((tname, vname, res))

def main():
    print("=" * 80)
    print("EXP 599 — SALIDA 2: ANOMALIA DEL SEGMENTO 0 (P0)")
    print("dbbi (7x13=91) + abba1 (8x13=104) = 15x13 (195) y matrixsumlist (28)")
    print("=" * 80)

    # 1. CONTROL POSITIVO
    print("\n[1] CONTROL POSITIVO")
    ct_p2 = load_b64_ct("ct_phase2.txt")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode())
    print("  ct_phase2 ('causality'):", res_p2["tipo"] if res_p2 else "FAIL", res_p2.get("racha") if res_p2 else None)

    ct_p32 = load_b64_ct("ct_phase32.txt")
    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, hashlib.sha256(pw_p32).hexdigest().encode())
    print("  ct_phase32:", res_p32["tipo"] if res_p32 else "FAIL", res_p32.get("racha") if res_p32 else None)

    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    with open(os.path.join(BASE_DIR, "tablero_genesis_14x14.json"), "r", encoding="utf-8") as f:
        tablero = json.load(f)

    dbbi = bloques["dbbi"]
    abba1 = bloques["abba1"]
    print(f"  len(dbbi)={len(dbbi)}, len(abba1)={len(abba1)}, sum={len(dbbi)+len(abba1)}")

    # Verify 28 sums of tablero_genesis_14x14.json
    # Check what char counts match matrixsumlist
    expected_rows = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
    expected_cols = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
    for ch in ["K", "W", "B", "Y", "F"]:
        r_sums = [sum(1 for c in row if c == ch) for row in tablero]
        c_sums = [sum(1 for r in range(14) if tablero[r][c] == ch) for c in range(14)]
        if r_sums == expected_rows or c_sums == expected_cols:
            print(f"  Match tablero char '{ch}': row_match={r_sums == expected_rows}, col_match={c_sums == expected_cols}")
    # Also check non-W (K+B+Y+F) or K+B+Y
    r_k = [sum(1 for c in row if c == "K") for row in tablero]
    c_k = [sum(1 for r in range(14) if tablero[r][c] == "K") for c in range(14)]
    r_w = [sum(1 for c in row if c == "W") for row in tablero]
    c_w = [sum(1 for r in range(14) if tablero[r][c] == "W") for c in range(14)]
    print(f"  Tablero 'K' row sums: {r_k} (sum={sum(r_k)})")
    print(f"  Tablero 'K' col sums: {c_k} (sum={sum(c_k)})")
    print(f"  Tablero 'W' row sums: {r_w} (sum={sum(r_w)})")
    print(f"  Tablero 'W' col sums: {c_w} (sum={sum(c_w)})")
    print(f"  Expected row sums:    {expected_rows} (sum={sum(expected_rows)})")
    print(f"  Expected col sums:    {expected_cols} (sum={sum(expected_cols)})")

    # Check which color set gives expected_rows / expected_cols
    from itertools import combinations
    chars = ["K", "W", "B", "Y", "F"]
    for k in range(1, 5):
        for comb in combinations(chars, k):
            rs = [sum(1 for c in row if c in comb) for row in tablero]
            cs = [sum(1 for r in range(14) if tablero[r][c] in comb) for c in range(14)]
            if rs == expected_rows and cs == expected_cols:
                print(f"  EXACT MATCH matrixsumlist = count of {comb}: rows={rs}, cols={cs}")

    # Check abba1 (104 bits) vs tablero / matrixsumlist
    print(f"  abba1 counts: {dict(Counter(abba1))}")
    print(f"  tablero cell counts: {dict(Counter(''.join(tablero)))}")

    targets = {
        "salphaseion": load_b64_ct("ct_salphaseion.txt"),
        "p32_trailing": load_b64_ct("ct_p32_trailing.txt"),
        "cosmic": load_b64_ct("ct_cosmic.txt"),
    }
    hit_log = []
    tested_counter = [0]

    # =========================================================================
    # 2. PRUEBA A — Matriz continua 15x13 = 195 (dbbi + abba1)
    # =========================================================================
    print("\n" + "=" * 80)
    print("[2] PRUEBA A — MATRIZ CONTINUA 15x13 = 195 (dbbi + abba1)")
    print("=" * 80)
    full_195 = dbbi + abba1
    rows_15 = [full_195[r * 13:(r + 1) * 13] for r in range(15)]
    print("  Col: " + " ".join(f"C{c:02d}" for c in range(13)))
    for r, row_str in enumerate(rows_15):
        tag = "dbbi " if r < 7 else "abba1"
        print(f"  R{r:02d} ({tag}): " + "  ".join(row_str))

    print("\n  Frecuencias e IC por columna (C00..C12):")
    print("  Col | dbbi(7) freq & IC        | abba1(8) freq & IC     | 15x13 freq & IC")
    dbbi_b_fracs = []
    abba_b_fracs = []
    abba_a_fracs = []
    for c in range(13):
        col_d = "".join(rows_15[r][c] for r in range(7))
        col_a = "".join(rows_15[r][c] for r in range(7, 15))
        col_all = col_d + col_a
        ic_d = calc_ic(col_d)
        ic_a = calc_ic(col_a)
        ic_all = calc_ic(col_all)
        fd = dict(sorted(Counter(col_d).items()))
        fa = dict(sorted(Counter(col_a).items()))
        dbbi_b_fracs.append(col_d.count("b") / 7.0)
        abba_b_fracs.append(col_a.count("b") / 8.0)
        abba_a_fracs.append(col_a.count("a") / 8.0)
        print(f"  C{c:02d} | IC={ic_d:.3f} b={col_d.count('b')}/7 {col_d} | IC={ic_a:.3f} b={col_a.count('b')}/8 {col_a} | IC={ic_all:.3f} b={col_all.count('b')}/15")

    print("\n  Rebote crítico C04, C06, C10:")
    for c in [4, 6, 10]:
        col_d = "".join(rows_15[r][c] for r in range(7))
        col_a = "".join(rows_15[r][c] for r in range(7, 15))
        print(f"    C{c:02d}: dbbi='{col_d}' (b={col_d.count('b')}/7) | abba1='{col_a}' (a={col_a.count('a')}/8, b={col_a.count('b')}/8)")

    r_bb = pearson_r(dbbi_b_fracs, abba_b_fracs)
    print(f"  Correlación Pearson (fracción 'b' en dbbi vs fracción 'b' en abba1 por columna): r = {r_bb:.4f}")

    # Mapear 195 celdas sobre tablero_genesis_14x14.json (excluyendo (7,4) == 'F')
    assert tablero[7][4] == "F", f"Expected 'F' at (7,4), got {tablero[7][4]}"
    valid_coords_row = [(r, c) for r in range(14) for c in range(14) if (r, c) != (7, 4)]
    valid_coords_col = [(r, c) for c in range(14) for r in range(14) if (r, c) != (7, 4)]

    # Espiral CCW desde (0,0) hacia adentro (down, right, up, left)
    def spiral_ccw_coords():
        visited = [[False]*14 for _ in range(14)]
        dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)] # down, right, up, left = CCW
        r, c, d = 0, 0, 0
        coords = []
        for _ in range(196):
            if (r, c) != (7, 4):
                coords.append((r, c))
            visited[r][c] = True
            nr, nc = r + dirs[d][0], c + dirs[d][1]
            if not (0 <= nr < 14 and 0 <= nc < 14 and not visited[nr][nc]):
                d = (d + 1) % 4
                nr, nc = r + dirs[d][0], c + dirs[d][1]
            r, c = nr, nc
        return coords

    def spiral_cw_coords():
        visited = [[False]*14 for _ in range(14)]
        dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)] # right, down, left, up = CW
        r, c, d = 0, 0, 0
        coords = []
        for _ in range(196):
            if (r, c) != (7, 4):
                coords.append((r, c))
            visited[r][c] = True
            nr, nc = r + dirs[d][0], c + dirs[d][1]
            if not (0 <= nr < 14 and 0 <= nc < 14 and not visited[nr][nc]):
                d = (d + 1) % 4
                nr, nc = r + dirs[d][0], c + dirs[d][1]
            r, c = nr, nc
        return coords

    mappings = {
        "row_major": valid_coords_row,
        "row_major_rev": list(reversed(valid_coords_row)),
        "col_major": valid_coords_col,
        "col_major_rev": list(reversed(valid_coords_col)),
        "spiral_ccw": spiral_ccw_coords(),
        "spiral_ccw_rev": list(reversed(spiral_ccw_coords())),
        "spiral_cw": spiral_cw_coords(),
        "spiral_cw_rev": list(reversed(spiral_cw_coords())),
    }

    print("\n  Mapeo de 195 celdas (dbbi+abba1) sobre tablero 14x14 (excl. (7,4)):")
    for mname, coords in mappings.items():
        assert len(coords) == 195
        by_color = {"B": [], "Y": [], "K": [], "W": []}
        by_color_dbbi = {"B": [], "Y": [], "K": [], "W": []}
        by_color_abba = {"B": [], "Y": [], "K": [], "W": []}
        for idx, (r, c) in enumerate(coords):
            col_ch = tablero[r][c]
            ch = full_195[idx]
            by_color[col_ch].append(ch)
            if idx < 91:
                by_color_dbbi[col_ch].append(ch)
            else:
                by_color_abba[col_ch].append(ch)
        s_B = "".join(by_color["B"])
        s_Y = "".join(by_color["Y"])
        s_BY = "".join(ch for idx, (r, c) in enumerate(coords) if tablero[r][c] in ("B", "Y") for ch in [full_195[idx]])
        s_K = "".join(by_color["K"])
        s_W = "".join(by_color["W"])
        if mname in ("spiral_ccw", "row_major", "col_major"):
            print(f"    [{mname}] B(15)='{s_B}' | Y(9)='{s_Y}' | BY(24)='{s_BY}' | K({len(s_K)}) IC={calc_ic(s_K):.4f} | W({len(s_W)}) IC={calc_ic(s_W):.4f}")
            print(f"      dbbi-only: B='{''.join(by_color_dbbi['B'])}' Y='{''.join(by_color_dbbi['Y'])}' | abba1-only: B='{''.join(by_color_abba['B'])}' Y='{''.join(by_color_abba['Y'])}'")
        for tag, cand in [("B", s_B), ("Y", s_Y), ("BY", s_BY), ("K", s_K), ("W", s_W),
                          ("dB", "".join(by_color_dbbi["B"])), ("dY", "".join(by_color_dbbi["Y"])),
                          ("aB", "".join(by_color_abba["B"])), ("aY", "".join(by_color_abba["Y"]))]:
            if cand:
                eval_candidate_all_targets(f"map_{mname}_{tag}", cand, targets, hit_log, tested_counter)

    # =========================================================================
    # 3. PRUEBA B — 28 valores de matrixsumlist sobre los 28 tokens dobles
    # =========================================================================
    print("\n" + "=" * 80)
    print("[3] PRUEBA B — TOKENIZACIÓN DE dbbi (b/e escapes) Y OPERADOR matrixsumlist (28)")
    print("=" * 80)
    tokens = []
    i = 0
    while i < len(dbbi):
        if dbbi[i] in ("b", "e") and i + 1 < len(dbbi):
            tokens.append(dbbi[i:i+2])
            i += 2
        else:
            tokens.append(dbbi[i])
            i += 1
    singles = [(idx, t) for idx, t in enumerate(tokens) if len(t) == 1]
    doubles = [(idx, t) for idx, t in enumerate(tokens) if len(t) == 2]
    print(f"  Total tokens: {len(tokens)} (simples={len(singles)}, dobles={len(doubles)})")
    print("  63 tokens:", " ".join(f"{idx}:{t}" for idx, t in enumerate(tokens)))
    print("  35 simples:", " ".join(f"{idx}:{t}" for idx, t in singles))
    print("  28 dobles: ", " ".join(f"{idx}:{t}" for idx, t in doubles))

    msl_rc = expected_rows + expected_cols
    msl_cr = expected_cols + expected_rows
    msl_orders = {
        "RC": msl_rc,
        "CR": msl_cr,
        "revRC": list(reversed(msl_rc)),
        "revCR": list(reversed(msl_cr)),
    }

    dbbi_alpha = sorted(set(dbbi)) # ['a','b','c','d','e','f','g','h','i'] (9 chars)
    alpha_str = "".join(dbbi_alpha)
    print(f"  Alfabeto de dbbi ({len(alpha_str)}): '{alpha_str}'")

    double_2nd = [t[1] for _, t in doubles]
    double_1st = [t[0] for _, t in doubles]
    double_2nd_str = "".join(double_2nd)
    print(f"  2da letra de los 28 tokens dobles: '{double_2nd_str}' (IC={calc_ic(double_2nd_str):.4f})")

    # Test a) Shift César / Beaufort (+val, -val, val-x) mod 26 and mod 9 on 2nd letter of 28 doubles
    print("\n  Muestras de Prueba B (operadores sobre 28 tokens dobles):")
    for oname, msl in msl_orders.items():
        # a1) mod 26
        c_plus26 = "".join(chr((ord(ch) - 97 + v) % 26 + 97) for ch, v in zip(double_2nd, msl))
        c_minus26 = "".join(chr((ord(ch) - 97 - v) % 26 + 97) for ch, v in zip(double_2nd, msl))
        c_beauf26 = "".join(chr((v - (ord(ch) - 97)) % 26 + 97) for ch, v in zip(double_2nd, msl))
        # a2) mod 9 (alfabeto dbbi a..i)
        c_plus9 = "".join(alpha_str[(alpha_str.index(ch) + v) % 9] for ch, v in zip(double_2nd, msl))
        c_minus9 = "".join(alpha_str[(alpha_str.index(ch) - v) % 9] for ch, v in zip(double_2nd, msl))
        c_beauf9 = "".join(alpha_str[(v - alpha_str.index(ch)) % 9] for ch, v in zip(double_2nd, msl))

        # b) Selección/repetición/eliminación/XOR según paridad / >7 / mod 2
        sel_even = "".join(t for (_, t), v in zip(doubles, msl) if v % 2 == 0)
        sel_odd = "".join(t for (_, t), v in zip(doubles, msl) if v % 2 == 1)
        sel_gt7 = "".join(t for (_, t), v in zip(doubles, msl) if v > 7)
        sel_le7 = "".join(t for (_, t), v in zip(doubles, msl) if v <= 7)
        sel2_even = "".join(ch for ch, v in zip(double_2nd, msl) if v % 2 == 0)
        sel2_odd = "".join(ch for ch, v in zip(double_2nd, msl) if v % 2 == 1)
        xor_esc_par = "".join(str((0 if t[0] == "b" else 1) ^ (v % 2)) for (_, t), v in zip(doubles, msl))
        # Repeat 2nd char v times? Or delete from 63 tokens?
        # Reconstruir 63 tokens aplicando el shift a los 28 dobles
        def rebuild_63(shifted_28):
            out = []
            di = 0
            for t in tokens:
                if len(t) == 2:
                    out.append(t[0] + shifted_28[di])
                    di += 1
                else:
                    out.append(t)
            return "".join(out)

        # c) Vigenère/Beaufort cíclico sobre los 63 tokens (sobre todos los chars de tokens, o sobre los 63 tokens)
        # On 91 chars of dbbi cyclically mod 26 / mod 9
        d91_plus26 = "".join(chr((ord(ch) - 97 + msl[idx % 28]) % 26 + 97) for idx, ch in enumerate(dbbi))
        d91_minus26 = "".join(chr((ord(ch) - 97 - msl[idx % 28]) % 26 + 97) for idx, ch in enumerate(dbbi))
        d91_plus9 = "".join(alpha_str[(alpha_str.index(ch) + msl[idx % 28]) % 9] for idx, ch in enumerate(dbbi))
        d91_minus9 = "".join(alpha_str[(alpha_str.index(ch) - msl[idx % 28]) % 9] for idx, ch in enumerate(dbbi))

        cands = {
            "d28_p26": c_plus26, "d28_m26": c_minus26, "d28_b26": c_beauf26,
            "d28_p9": c_plus9, "d28_m9": c_minus9, "d28_b9": c_beauf9,
            "full_p26": rebuild_63(c_plus26), "full_m26": rebuild_63(c_minus26),
            "full_p9": rebuild_63(c_plus9), "full_m9": rebuild_63(c_minus9),
            "sel_even": sel_even, "sel_odd": sel_odd, "sel_gt7": sel_gt7, "sel_le7": sel_le7,
            "sel2_even": sel2_even, "sel2_odd": sel2_odd, "xor_esc_par": xor_esc_par,
            "d91_p26": d91_plus26, "d91_m26": d91_minus26, "d91_p9": d91_plus9, "d91_m9": d91_minus9,
        }
        if oname in ("RC", "CR"):
            print(f"    [{oname}] d28_p26='{c_plus26}' (IC={calc_ic(c_plus26):.4f})")
            print(f"    [{oname}] d28_m26='{c_minus26}' (IC={calc_ic(c_minus26):.4f})")
            print(f"    [{oname}] d28_p9 ='{c_plus9}' (IC={calc_ic(c_plus9):.4f})")
            print(f"    [{oname}] d28_m9 ='{c_minus9}' (IC={calc_ic(c_minus9):.4f})")
            print(f"    [{oname}] xor_esc_par='{xor_esc_par}'")
        for cname, cval in cands.items():
            eval_candidate_all_targets(f"msl_{oname}_{cname}", cval, targets, hit_log, tested_counter)

    # =========================================================================
    # 4. ABLACIÓN (CAPA 4): 1,000 permutaciones
    # =========================================================================
    print("\n" + "=" * 80)
    print("[4] ABLACIÓN ESTADÍSTICA (1,000 permutaciones)")
    print("=" * 80)
    rng = random.Random(42)

    # 4a) Correlación columna a columna dbbi vs abba1
    obs_r = r_bb
    perm_rs = []
    abba_list = list(abba1)
    for _ in range(1000):
        rng.shuffle(abba_list)
        p_fracs = [sum(1 for r in range(8) if abba_list[r * 13 + c] == "b") / 8.0 for c in range(13)]
        perm_rs.append(pearson_r(dbbi_b_fracs, p_fracs))
    mean_r = sum(perm_rs) / len(perm_rs)
    std_r = math.sqrt(sum((x - mean_r) ** 2 for x in perm_rs) / len(perm_rs))
    z_r = (obs_r - mean_r) / std_r if std_r > 0 else 0.0
    p_r = sum(1 for x in perm_rs if abs(x) >= abs(obs_r)) / len(perm_rs)
    print(f"  Alineación columna-a-columna dbbi vs abba1 (fracción 'b'):")
    print(f"    obs r = {obs_r:.4f} | null mean = {mean_r:.4f}, std = {std_r:.4f} | Z = {z_r:.3f}, two-sided p = {p_r:.4f}")

    # 4b) Conteo de 'b' en C04, C06, C10 en abba1 vs permutaciones
    obs_c4610_b = sum(rows_15[r][c] == "b" for r in range(7, 15) for c in (4, 6, 10))
    perm_c4610 = []
    for _ in range(1000):
        rng.shuffle(abba_list)
        perm_c4610.append(sum(abba_list[r * 13 + c] == "b" for r in range(8) for c in (4, 6, 10)))
    mean_c = sum(perm_c4610) / len(perm_c4610)
    std_c = math.sqrt(sum((x - mean_c) ** 2 for x in perm_c4610) / len(perm_c4610))
    z_c = (obs_c4610_b - mean_c) / std_c if std_c > 0 else 0.0
    p_c = sum(1 for x in perm_c4610 if abs(x - mean_c) >= abs(obs_c4610_b - mean_c)) / len(perm_c4610)
    print(f"  Conteo de 'b' en C04,C06,C10 de abba1 (de 24 celdas):")
    print(f"    obs = {obs_c4610_b}/24 | null mean = {mean_c:.2f}, std = {std_c:.2f} | Z = {z_c:.3f}, two-sided p = {p_c:.4f}")

    # 4c) Tokenización de dbbi: número de tokens dobles (28) vs 1,000 permutaciones de dbbi
    def count_double_tokens(s):
        cnt = 0
        idx = 0
        while idx < len(s):
            if s[idx] in ("b", "e") and idx + 1 < len(s):
                cnt += 1
                idx += 2
            else:
                idx += 1
        return cnt

    obs_dbl = len(doubles)
    perm_dbls = []
    dbbi_list = list(dbbi)
    for _ in range(1000):
        rng.shuffle(dbbi_list)
        perm_dbls.append(count_double_tokens("".join(dbbi_list)))
    mean_d = sum(perm_dbls) / len(perm_dbls)
    std_d = math.sqrt(sum((x - mean_d) ** 2 for x in perm_dbls) / len(perm_dbls))
    z_d = (obs_dbl - mean_d) / std_d if std_d > 0 else 0.0
    p_d = sum(1 for x in perm_dbls if abs(x - mean_d) >= abs(obs_dbl - mean_d)) / len(perm_dbls)
    print(f"  Tokens dobles (b*/e*) en dbbi:")
    print(f"    obs = {obs_dbl} | null mean = {mean_d:.2f}, std = {std_d:.2f} | Z = {z_d:.3f}, two-sided p = {p_d:.4f}")

    # 4d) Leave-one-out / leave-two-out ablation on C04, C06, C10
    for excl_name, excl_cols in [("sin C04", {4}), ("sin C06", {6}), ("sin C04,C06", {4, 6}), ("sin C04,C06,C10", {4, 6, 10})]:
        sub_d = [dbbi_b_fracs[c] for c in range(13) if c not in excl_cols]
        sub_a = [abba_b_fracs[c] for c in range(13) if c not in excl_cols]
        print(f"  Ablación correlación {excl_name}: r = {pearson_r(sub_d, sub_a):.4f}")

    # 4e) Numeric / base-9 / base-10 & 15x13 columnar readouts
    # Leer matriz 15x13 por columnas, espiral, y aplicar matrixsumlist en digitos a..i -> 0..8 / 1..9
    col_read_15x13 = "".join(rows_15[r][c] for c in range(13) for r in range(15))
    col_read_dbbi = "".join(rows_15[r][c] for c in range(13) for r in range(7))
    col_read_abba = "".join(rows_15[r][c] for c in range(13) for r in range(7, 15))
    for tag, s in [("15x13_col", col_read_15x13), ("dbbi_col", col_read_dbbi), ("abba_col", col_read_abba)]:
        eval_candidate_all_targets(tag, s, targets, hit_log, tested_counter)
        eval_candidate_all_targets(tag + "_rev", s[::-1], targets, hit_log, tested_counter)

    for oname, msl in msl_orders.items():
        # a..i -> 0..8 and 1..9
        d0 = [alpha_str.index(ch) for ch in double_2nd]
        d1 = [alpha_str.index(ch) + 1 for ch in double_2nd]
        s_sum0 = "".join(str((x + v) % 10) for x, v in zip(d0, msl))
        s_sum1 = "".join(str((x + v) % 10) for x, v in zip(d1, msl))
        s_cat0 = "".join(str(x + v) for x, v in zip(d0, msl))
        s_cat1 = "".join(str(x + v) for x, v in zip(d1, msl))
        for tag, s in [("sum0_m10", s_sum0), ("sum1_m10", s_sum1), ("cat0", s_cat0), ("cat1", s_cat1)]:
            eval_candidate_all_targets(f"num_{oname}_{tag}", s, targets, hit_log, tested_counter)

    # =========================================================================
    # RESUMEN DE ORÁCULO AES
    # =========================================================================
    print("\n" + "=" * 80)
    print(f"[5] RESUMEN DE EVALUACIONES AES: {tested_counter[0]} pruebas, {len(hit_log)} hits")
    print("=" * 80)
    for h in hit_log:
        print("  HIT:", h)

if __name__ == "__main__":
    main()
