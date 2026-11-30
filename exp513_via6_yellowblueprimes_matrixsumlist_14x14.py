"""
Exp 513 — Ejecución Profunda de Vía 6 (Complementaria B):
`yellowblueprimes + matrixsumlist` directo en la Primera Pieza (14x14).

Protocolo /strict-compliance (Sección 11):
- Ingesta exacta de las 15 celdas Azules y 9 celdas Amarillas en la matriz 14x14 de `puzzle.png`
  (todas caen en 8k+7 de la espiral de Ulam antihoraria desde (7,6)).
- Control positivo obligatorio sobre Fase 2 ('causality').
- Familias ortogonales:
  A) `matrixsumlist` (sumas por fila y por columna de 14x14) usando ÚNICAMENTE celdas Amarillas y Azules
     (blancas y negras = 0), bajo pesos: (B=1,Y=1), (B=1,Y=2), (B=2,Y=1), (B=1,Y=-1), (Ulam 8k+7), (primos 8k+7).
  B) Primos reales de `8k+7` (los 11 primos entre 7..191) y primos `k`, divididos en Amarillos vs Azules
     (sumas, concatenaciones, productos, hex, mod 26).
  C) Combinación en la receta del Mensaje Maestro 2023 (4 slots: YBP + MSL + lastwords + yinyang)
     y en `salph_inner` / `p32_trailing` / `cosmic`.
"""

import os
import sys
import hashlib
import base64

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import evaluar_candidato_aes

BLUE = [(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(9,2),(12,1),(13,2),(8,13),(11,8),(13,10)]
YELLOW = [(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)]

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    return all(n % d != 0 for d in range(2, int(n ** 0.5) + 1))

def ulam_ccw(rows, cols, cr, cc):
    pos = [(cr, cc)]
    dirs = [(0,1),(-1,0),(0,-1),(1,0)]
    step = 1
    r, c = cr, cc
    while len(pos) < rows * cols:
        for di in range(4):
            dr, dc = dirs[di]
            for _ in range(step):
                r += dr; c += dc
                if 0 <= r < rows and 0 <= c < cols:
                    pos.append((r, c))
            if di % 2 == 1:
                step += 1
    return pos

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
    print("EXP 513: VÍA 6 — YELLOWBLUEPRIMES + MATRIXSUMLIST EN 14x14")
    print("=" * 76)

    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    ctrl = evaluar_candidato_aes(ct_p2, sha256_hex("causality").encode())
    assert ctrl and ctrl["tipo"] == "ASCII_TEXT", "Fallo control positivo!"
    print("[OK] Control positivo Fase 2 ('causality') verificado.")

    cts = load_ciphertexts()
    sp = ulam_ccw(14, 14, 7, 6)
    pos_of = {p: i + 1 for i, p in enumerate(sp)}

    blue_set = set(BLUE)
    yellow_set = set(YELLOW)
    cands = set()

    # FAMILIA A: matrixsumlist (14 filas + 14 cols) solo sobre celdas Yellow & Blue
    weight_modes = {
        "B1_Y1": lambda r, c: 1 if (r, c) in (blue_set | yellow_set) else 0,
        "B1_Y2": lambda r, c: 1 if (r, c) in blue_set else (2 if (r, c) in yellow_set else 0),
        "B2_Y1": lambda r, c: 2 if (r, c) in blue_set else (1 if (r, c) in yellow_set else 0),
        "Ulam_BY": lambda r, c: pos_of[(r, c)] if (r, c) in (blue_set | yellow_set) else 0,
        "Prime_Ulam_BY": lambda r, c: pos_of[(r, c)] if ((r, c) in (blue_set | yellow_set) and is_prime(pos_of[(r, c)])) else 0,
    }

    ybp_candidates = []
    for wname, wfn in weight_modes.items():
        mat = [[wfn(r, c) for c in range(14)] for r in range(14)]
        row_sums = [sum(mat[r]) for r in range(14)]
        col_sums = [sum(mat[r][c] for r in range(14)) for c in range(14)]
        s_rows = "".join(str(x) for x in row_sums)
        s_cols = "".join(str(x) for x in col_sums)
        s_both = s_rows + s_cols
        s_total = str(sum(row_sums))
        print(f"  [{wname:13s}] row_sums={row_sums} | col_sums={col_sums} | total={s_total}")
        cands.update([s_rows, s_cols, s_both, s_total, s_both.replace("0", "")])
        ybp_candidates.extend([s_both, s_rows, s_cols, s_total])

    # FAMILIA B: Primos en 8k+7 divididos por Yellow vs Blue
    y_primes, b_primes = [], []
    y_all, b_all = [], []
    for k in range(24):
        num = 8 * k + 7
        cell = [p for p, n in pos_of.items() if n == num][0]
        if cell in yellow_set:
            y_all.append(num)
            if is_prime(num): y_primes.append(num)
        elif cell in blue_set:
            b_all.append(num)
            if is_prime(num): b_primes.append(num)

    print(f"  Yellow 8k+7: {y_all} (sum={sum(y_all)}) | Primos: {y_primes} (sum={sum(y_primes)})")
    print(f"  Blue   8k+7: {b_all} (sum={sum(b_all)}) | Primos: {b_primes} (sum={sum(b_primes)})")

    yb_pairs = [
        ("".join(map(str, y_primes)), "".join(map(str, b_primes))),
        (str(sum(y_primes)), str(sum(b_primes))),
        ("".join(map(str, y_all)), "".join(map(str, b_all))),
        (str(sum(y_all)), str(sum(b_all))),
        ("9", "15"),
    ]
    for yv, bv in yb_pairs:
        cands.update([f"{yv}{bv}", f"{bv}{yv}", f"{yv} {bv}", f"{bv} {yv}"])
        ybp_candidates.extend([f"{yv}{bv}", f"{bv}{yv}"])

    # FAMILIA C: Combinación directa en la receta de 4 slots (YBP + MSL + lastwords + yinyang)
    msl_opts = ["13112202153382732", "6108766549978798108108736759668", "matrixsumlist", "138"]
    lw_opts = ["lastwordsbeforearchichoice", "ciaobellao", "theproblemischoice"]
    yy_opts = ["", "yinyang", "8686", "159", "halfandbetterhalf"]

    for yb in set(ybp_candidates):
        for msl in msl_opts:
            for lw in lw_opts:
                for yy in yy_opts:
                    cands.add(f"{yb}{msl}{lw}{yy}")

    print(f"Total candidatos únicos Vía 6: {len(cands)}")

    hits = []
    tested = 0
    for cand in sorted(cands):
        if not cand:
            continue
        for pw_bytes in [sha256_hex(cand).encode("ascii"), cand.encode("utf-8")]:
            for ct_name, ct_raw in cts.items():
                tested += 1
                res = evaluar_candidato_aes(ct_raw, pw_bytes)
                if res:
                    hits.append((ct_name, cand, res))
                    print(f"[HIT!] {ct_name}: {cand!r} -> {res}")

    print(f"Total evaluaciones AES-256-CBC en Vía 6: {tested} | Hits: {len(hits)}")

if __name__ == "__main__":
    main()
