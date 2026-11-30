"""
Exp 509c — Profundización Exhaustiva de Vía 2 sobre los 42 Pares de dbbi (IC = 0.05343, 24 pares únicos):
1) Operaciones aritméticas internas de cada uno de los 42 pares (x+y, x-y, y-x, x*y, base-9 mod 26, XOR).
2) Tablas EBCDIC 3x9 / Polybius 9x9 / Nihilist con alfabetos clave del puzzle (FUBCDORA..., THEMATRIXHASYOU,
   CAUSALITY, THISPASSWORD, LASTWORDSBEFOREARCHICHOICE, MATRIXSUMLIST).
3) Interacción entre los 42 pares de dbbi y los 42 pares de M91 (sin C12) y con la columna C12 (7 chars) como llave por fila.
4) Análisis de patrón de isomorfismo (patrón de los 24 símbolos únicos en longitud 42) y búsqueda de sub-palabras
   con repetición 'A B C C D C' (Row F1: bi ha be be ih be) y 'E E C F E G' (Row F2: ge ge be bb ge hh).
5) Evaluación contra salph_inner, p32_trailing y cosmic en gsmg_oracle.py.
"""

import os
import sys
import hashlib
import base64
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import evaluar_candidato_aes

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
M91  = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

def make_keyed_alpha(kw: str, size: int = 27) -> str:
    seen = []
    for c in kw.lower() + "abcdefghijklmnopqrstuvwxyz.":
        if c not in seen:
            seen.append(c)
        if len(seen) == size:
            break
    return "".join(seen)

def load_ciphertexts():
    cts = {}
    for name, fname in [
        ("salph_inner", "ct_salphaseion.txt"),
        ("p32_trailing", "ct_p32_trailing.txt"),
        ("cosmic", "ct_cosmic.txt"),
    ]:
        p = os.path.join(BASE_DIR, fname)
        if os.path.exists(p):
            with open(p, "rb") as f:
                raw = f.read().strip()
                cts[name] = raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))
    return cts

def main():
    print("=" * 76)
    print("EXP 509c: DISECCIÓN PROFUNDA DE LOS 42 PARES DE DBBI (24 ÚNICOS, IC=0.05343)")
    print("=" * 76)

    rows_d = [DBBI[r*13:(r+1)*13] for r in range(7)]
    rows_m = [M91[r*13:(r+1)*13] for r in range(7)]

    c12_d = [ord(r[12]) - 96 for r in rows_d]  # [7, 7, 5, 6, 2, 6, 5]
    c12_m = [ord(r[12]) - 65 for r in rows_m]  # A, S, Y, F, F, E, E

    pairs_42 = []
    pairs_42_row_idx = []
    for r_idx, r in enumerate(rows_d):
        for c in range(0, 12, 2):
            pairs_42.append(r[c:c+2])
            pairs_42_row_idx.append(r_idx)

    cands = set()

    # =========================================================================
    # 1. OPERACIONES ARITMÉTICAS INTERNAS DE CADA PAR (x, y) -> 42 LETRAS
    # =========================================================================
    print("\n[1] Operaciones aritméticas internas de cada par (x, y in 1..9) -> 42 chars:")
    X = [ord(p[0]) - 96 for p in pairs_42]
    Y = [ord(p[1]) - 96 for p in pairs_42]

    pair_ops = {
        "x_plus_y_a1":       "".join(chr((x + y - 1) % 26 + 97) for x, y in zip(X, Y)),
        "x_plus_y_a0":       "".join(chr((x + y) % 26 + 97) for x, y in zip(X, Y)),
        "x_minus_y_mod26":   "".join(chr((x - y) % 26 + 97) for x, y in zip(X, Y)),
        "y_minus_x_mod26":   "".join(chr((y - x) % 26 + 97) for x, y in zip(X, Y)),
        "x_mul_y_mod26_a1":  "".join(chr((x * y - 1) % 26 + 97) for x, y in zip(X, Y)),
        "base9_xy_mod26":    "".join(chr(((x - 1) * 9 + (y - 1)) % 26 + 97) for x, y in zip(X, Y)),
        "base9_yx_mod26":    "".join(chr(((y - 1) * 9 + (x - 1)) % 26 + 97) for x, y in zip(X, Y)),
        "base10_xy_mod26":   "".join(chr((x * 10 + y) % 26 + 97) for x, y in zip(X, Y)),
        "base10_yx_mod26":   "".join(chr((y * 10 + x) % 26 + 97) for x, y in zip(X, Y)),
        "xor_xy_a1":         "".join(chr(((x ^ y) - 1) % 26 + 97) for x, y in zip(X, Y)),
        # Con C12[row] restado o sumado:
        "base9_xy_minus_C12": "".join(chr(((x - 1) * 9 + (y - 1) - c12_d[r]) % 26 + 97) for x, y, r in zip(X, Y, pairs_42_row_idx)),
        "base9_xy_plus_C12":  "".join(chr(((x - 1) * 9 + (y - 1) + c12_d[r]) % 26 + 97) for x, y, r in zip(X, Y, pairs_42_row_idx)),
    }
    for k, v in pair_ops.items():
        print(f"  {k:20s}: {v}")
        cands.add(v)
        cands.add(v[::-1])

    # =========================================================================
    # 2. TABLAS EBCDIC 3x9 CON ALFABETOS CLAVE DEL PUZZLE
    # =========================================================================
    print("\n[2] Decodificación 3x9 de los 42 pares con alfabetos clave del puzzle:")
    keywords = [
        "abcdefghijklmnopqrstuvwxyz.",
        "fubcdoralethingkymvpsjqzxw.",
        "fubcdora.lethingkymvpsjqzxw",
        "thematrixhasyou",
        "causality",
        "thispassword",
        "lastwordsbeforearchichoice",
        "matrixsumlist",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    ]
    for kw in keywords:
        alpha27 = make_keyed_alpha(kw, 27)
        for z_fn_name, z_fn in [
            ("mod3", lambda v: (v - 1) % 3),
            ("div3", lambda v: (v - 1) // 3),
            ("b0_ef1_gh2", lambda v: 0 if v <= 2 else (1 if v <= 6 else 2)),
        ]:
            s_xy = "".join(alpha27[z_fn(x) * 9 + (y - 1)] for x, y in zip(X, Y))
            s_yx = "".join(alpha27[z_fn(y) * 9 + (x - 1)] for x, y in zip(X, Y))
            cands.update([s_xy, s_yx, s_xy.replace(".", ""), s_yx.replace(".", "")])
            if kw in ("fubcdoralethingkymvpsjqzxw.", "thematrixhasyou") and z_fn_name == "mod3":
                print(f"  [{kw[:16]:16s} | {z_fn_name}] XY: {s_xy} | YX: {s_yx}")

    # =========================================================================
    # 3. ANÁLISIS DE PATRÓN DE ISOMORFISMO EN FILA 1 ('bi ha be be ih be') Y FILA 2 ('ge ge be bb ge hh')
    # =========================================================================
    print("\n[3] Análisis de patrón estructural de los 42 pares:")
    # Mapeamos los 24 pares únicos a A..X en orden de aparición
    uniq_map = {}
    pat_chars = []
    for p in pairs_42:
        if p not in uniq_map:
            uniq_map[p] = chr(65 + len(uniq_map))
        pat_chars.append(uniq_map[p])
    pat_str = "".join(pat_chars)
    print(f"  Patrón canónico 42 pares (A..X): {pat_str}")
    for r in range(7):
        r_pairs = " ".join(pairs_42[r*6:(r+1)*6])
        r_pat   = " ".join(pat_str[r*6:(r+1)*6])
        print(f"    Fila F{r}: {r_pairs}  -->  {r_pat}")

    # ¡MIRA POR QUÉ APARECEN TANTOS 'be' Y 'bf' EN LOS 42 PARES!
    # Verifiquemos en qué columnas (0..5) de los 6 pares cae cada 'be' y cada 'bf':
    print("\n[4] Distribución posicional por columna de par (P0..P5) de 'be' y 'bf':")
    for p_col in range(6):
        col_pairs = [pairs_42[r*6 + p_col] for r in range(7)]
        print(f"  Par-Columna P{p_col} (C{p_col*2:02d},C{p_col*2+1:02d}): {col_pairs}")

    # Evaluar todos los candidatos contra el Oráculo
    cts = load_ciphertexts()
    hits = []
    tested = 0
    for cand in sorted(cands):
        for pw_bytes in [hashlib.sha256(cand.encode()).hexdigest().encode(), cand.encode()]:
            for ct_name, ct_raw in cts.items():
                tested += 1
                res = evaluar_candidato_aes(ct_raw, pw_bytes)
                if res:
                    hits.append((ct_name, cand, res))
                    print(f"[HIT!] {ct_name}: {cand} -> {res}")

    print(f"\nTotal evaluaciones AES-256-CBC en Exp 509c: {tested} | Hits: {len(hits)}")

if __name__ == "__main__":
    main()
