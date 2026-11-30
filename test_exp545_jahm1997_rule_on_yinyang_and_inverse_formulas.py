"""
Exp 545: La Regla de jahm1997 (que dio yellowblueprimes = 479 / 484 sobre las 24 celdas de color)
aplicada de forma identica y simetrica a YINYANG (las 86 celdas negras Yin y 86 blancas Yang
del tablero 14x14, y los pi(570)=104 primos de faed), mas las formulas inversas exactas de
abba1/agda/cfob.
"""

import base64
import hashlib
import time
from pathlib import Path
from PIL import Image
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def first_n_primes(n: int) -> list:
    primes = []
    cand = 2
    while len(primes) < n:
        if all(cand % p != 0 for p in primes if p * p <= cand):
            primes.append(cand)
        cand += 1
    return primes


def spiral_14x14_ccw() -> list:
    # Exact Phase 0 matrix.js CCW spiral starting from TL (0,0) going DOWN first, or standard CW/CCW
    # Let's include both standard CW (right first) and CCW (down first) on 14x14
    def cw_coords(R, C):
        res = []
        t, b, l, r = 0, R - 1, 0, C - 1
        while t <= b and l <= r:
            for c in range(l, r + 1):
                res.append((t, c))
            t += 1
            for row in range(t, b + 1):
                res.append((row, r))
            r -= 1
            if t <= b:
                for c in range(r, l - 1, -1):
                    res.append((b, c))
                b -= 1
            if l <= r:
                for row in range(b, t - 1, -1):
                    res.append((row, l))
                l += 1
        return res

    cw = cw_coords(14, 14)
    ccw = [(c, r) for r, c in cw]
    return cw, ccw


def extract_14x14_colors() -> list:
    # 70x70 subcells (each 15x15 px inside 1047x1047), majority vote per 5x5 subcells -> exact 86/85/15/9/1
    im = Image.open(BASE_DIR / "puzzle.png").convert("RGB")
    px = im.load()
    grid14 = []
    for r in range(14):
        row = []
        for c in range(14):
            votes = {}
            for sr in range(5):
                for sc in range(5):
                    x = min(1046, (c * 5 + sc) * 15 + 7)
                    y = min(1046, (r * 5 + sr) * 15 + 7)
                    rgb = px[x, y]
                    votes[rgb] = votes.get(rgb, 0) + 1
            dom = max(votes.items(), key=lambda kv: kv[1])[0]
            if dom == (0, 0, 0):
                row.append("K")  # Black (Yin) = 86
            elif dom == (255, 255, 255):
                row.append("W")  # White = 85
            elif dom == (254, 254, 254):
                row.append("F")  # FEFEFE = 1
            elif dom == (63, 72, 204):
                row.append("B")  # Blue = 15
            elif dom == (255, 242, 0):
                row.append("Y")  # Yellow = 9
            else:
                row.append("?")
        grid14.append(row)
    return grid14


def main():
    t0 = time.time()
    print("Hola jahm1997!")

    # 1) Controles positivos AES
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256"
    )
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"),
        hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"),
        md="sha256",
    )
    assert res_p2 and res_p32
    print(f"[OK] Controles positivos AES: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")

    # 2) Verificar extraccion exacta del tablero 14x14 y la Regla de jahm1997 (479 / 484)
    grid14 = extract_14x14_colors()
    flat_rm = [grid14[r][c] for r in range(14) for c in range(14)]
    assert flat_rm.count("K") == 86 and flat_rm.count("W") == 85 and flat_rm.count("F") == 1
    assert flat_rm.count("B") == 15 and flat_rm.count("Y") == 9
    print("[OK] Tablero 14x14 verificado: K(Yin)=86, W+F(Yang)=86, Blue=15, Yellow=9")

    primes_200 = first_n_primes(200)
    PSET = set(primes_200)

    # Verificar Regla de jahm1997 en las 24 celdas de color
    Y_POS_JOSEPH = [5, 9, 10, 15, 18, 19, 21, 22, 24]
    y_sum = sum(primes_200[p - 1] for p in Y_POS_JOSEPH)
    b_sum = sum(primes_200[p - 1] for p in range(1, 25) if p not in Y_POS_JOSEPH)
    assert y_sum == 479 and b_sum == 484
    print(f"[OK] Control positivo Regla de jahm1997 en 24 celdas de color: Yellow={y_sum}, Blue={b_sum} -> {y_sum}{b_sum}")

    cw_coords, ccw_coords = spiral_14x14_ccw()
    orders = [
        ("row_major", [(r, c) for r in range(14) for c in range(14)]),
        ("col_major", [(r, c) for c in range(14) for r in range(14)]),
        ("spiral_cw", cw_coords),
        ("spiral_ccw", ccw_coords),
        ("spiral_cw_rev", cw_coords[::-1]),
        ("spiral_ccw_rev", ccw_coords[::-1]),
    ]

    yy_candidates = set()
    print("\n--- Regla de jahm1997 aplicada a YIN (86 negras) y YANG (86 blancas) ---")
    for oname, coords in orders:
        seq = [grid14[r][c] for r, c in coords]
        # M1: Las 172 celdas Yin/Yang (excluyendo las 24 de color) -> n-esimo primo p_1..p_172
        yy_only = [ch for ch in seq if ch in ("K", "W", "F")]
        assert len(yy_only) == 172
        yin_m1 = sum(primes_200[i] for i, ch in enumerate(yy_only) if ch == "K")
        yang_m1 = sum(primes_200[i] for i, ch in enumerate(yy_only) if ch in ("W", "F"))
        yang85_m1 = sum(primes_200[i] for i, ch in enumerate(yy_only) if ch == "W")

        # M2: Las 196 celdas completas -> n-esimo primo p_1..p_196
        yin_m2 = sum(primes_200[i] for i, ch in enumerate(seq) if ch == "K")
        yang_m2 = sum(primes_200[i] for i, ch in enumerate(seq) if ch in ("W", "F"))

        # M3: Suma de indices 1-based (1..172 y 1..196)
        yin_idx172 = sum(i + 1 for i, ch in enumerate(yy_only) if ch == "K")
        yang_idx172 = sum(i + 1 for i, ch in enumerate(yy_only) if ch in ("W", "F"))

        # M4: Solo las posiciones 1-based que SON PRIMAS
        yin_ppos = sum(i + 1 for i, ch in enumerate(seq) if (i + 1) in PSET and ch == "K")
        yang_ppos = sum(i + 1 for i, ch in enumerate(seq) if (i + 1) in PSET and ch in ("W", "F"))

        print(
            f"  {oname:14s} | M1(172->p_n): Yin={yin_m1} Yang={yang_m1} (W85={yang85_m1}) | "
            f"M2(196->p_n): Yin={yin_m2} Yang={yang_m2} | M3(idx): {yin_idx172}/{yang_idx172} | M4(ppos): {yin_ppos}/{yang_ppos}"
        )

        for a, b in [
            (yin_m1, yang_m1),
            (yin_m1, yang85_m1),
            (yin_m2, yang_m2),
            (yin_idx172, yang_idx172),
            (yin_ppos, yang_ppos),
        ]:
            yy_candidates.update([
                f"{a}{b}", f"{b}{a}", f"{a}", f"{b}", f"{a+b}", f"{abs(a-b)}",
                f"{a}_{b}", f"{b}_{a}",
            ])

    # M5: La misma regla sobre faed (570 chars -> pi(570)=104 primos <= 570)
    raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, agda, cfob, _, _ = raw_soup.split("z")
    dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]
    primes_104 = [p for p in primes_200 if p <= 570]
    assert len(primes_104) == 104
    # En faed, los 104 indices primos: dividir entre digitos primos {b,c,e,g} (Yin/Yang) y compuestos {a,d,f,h,i}
    f_vals = [ord(c) - ord("a") + 1 for c in faed]
    faed_p_pri = sum(p for p in primes_104 if faed[p - 1] in "bceg")
    faed_p_cmp = sum(p for p in primes_104 if faed[p - 1] not in "bceg")
    faed_v_pri = sum(f_vals[p - 1] for p in primes_104 if faed[p - 1] in "bceg")
    faed_v_cmp = sum(f_vals[p - 1] for p in primes_104 if faed[p - 1] not in "bceg")
    print(f"\n--- Regla de jahm1997 en faed (pi(570)=104 primos) ---")
    print(f"  Suma de primos p<=570 donde faed[p] es primo vs compuesto: {faed_p_pri} / {faed_p_cmp} (total={faed_p_pri+faed_p_cmp})")
    print(f"  Suma de valores faed[p] en los 104 primos (primos vs comp): {faed_v_pri} / {faed_v_cmp} (total={faed_v_pri+faed_v_cmp})")
    for a, b in [(faed_p_pri, faed_p_cmp), (faed_v_pri, faed_v_cmp), (1348, 1731), (234, 188)]:
        yy_candidates.update([f"{a}{b}", f"{b}{a}", f"{a+b}", f"{abs(a-b)}"])

    # Combinar en la Receta de 4 ingredientes (con tu yellowblueprimes = 479484 / 479 / 484 / 963)
    YBP_VALS = ["479484", "484479", "963", "479", "484", "yellowblueprimes"]
    MSL_VALS = ["6108766549978798108108736759668", "matrixsumlist"]
    LWB_VALS = ["ciaobellao", "lastwordsbeforearchichoice"]

    all_cands = set(yy_candidates)
    for ybp in YBP_VALS:
        for msl in MSL_VALS:
            for lwb in LWB_VALS:
                for yy in yy_candidates:
                    all_cands.add(f"{ybp}{msl}{lwb}{yy}")
                    all_cands.add(f"{ybp}_{msl}_{lwb}_{yy}")

    pws = set()
    for c in all_cands:
        b = c.encode("utf-8")
        pws.add(b)
        pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    cts = [
        ("cosmic", load_ct("ct_cosmic.txt")),
        ("salph_inner", load_ct("ct_salphaseion.txt")),
        ("p32_trailing", load_ct("ct_p32_trailing.txt")),
    ]

    evals = 0
    hits = 0
    for pw in sorted(pws):
        for ct_name, ct_raw in cts:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    hits += 1
                    print(f"[HIT!] {ct_name} ({md}) {pw[:60]} -> {res}")

    print("\n=== RESULTADOS EXP 545 (REGLA DE JAHM1997 EN YINYANG + FAED 104 PRIMOS) ===")
    print(f"Candidatos YinYang unicos: {len(yy_candidates)} | Passphrases totales: {len(pws)} | Evaluaciones AES: {evals}")
    print(f"Hits reales: {hits}")
    print(f"Tiempo: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
