"""
Exp 540: Re-indexado en espiral (como matrix.js en Fase 0) de dbbi (91) y faed (570)
+ Regla binaria de primos {b,c,e,g} vs compuestos {a,d,f,h,i} + firma de escapes:
  1) Control positivo obligatorio: abba1 -> matrixsumlist, abba2 -> enter, y espiral
     sintetica en matriz 19x30 recuperada al 100%.
  2) Espirales completas (4 esquinas x CW/CCW x inward/outward, lectura e inversa)
     sobre dbbi (7x13, 13x7) y faed (19x30, 30x19, 15x38, 38x15, 10x57, 57x10).
  3) Evaluacion pura (sin fuerza bruta AES):
     - A: Binario de primos {b,c,e,g}=1/0 -> ASCII 8-bit (offsets 0..7)
     - B: IC de tokens de 2 escapes (dbbi: b,e; faed: g,i) y hill-climbing en los top IC.
"""

import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def spiral_indices(rows: int, cols: int, corner: int = 0, cw: bool = True) -> list:
    # corner: 0=TL, 1=TR, 2=BR, 3=BL
    # Generate standard TL CW spiral on (rows, cols) or (cols, rows) then transform
    def base_cw(R, C):
        res = []
        top, bot, left, right = 0, R - 1, 0, C - 1
        while top <= bot and left <= right:
            for c in range(left, right + 1):
                res.append((top, c))
            top += 1
            for r in range(top, bot + 1):
                res.append((r, right))
            right -= 1
            if top <= bot:
                for c in range(right, left - 1, -1):
                    res.append((bot, c))
                bot -= 1
            if left <= right:
                for r in range(bot, top - 1, -1):
                    res.append((r, left))
                left += 1
        return res

    if cw:
        if corner == 0:
            coords = base_cw(rows, cols)
        elif corner == 1:
            coords = [(c, cols - 1 - r) for r, c in base_cw(cols, rows)]
        elif corner == 2:
            coords = [(rows - 1 - r, cols - 1 - c) for r, c in base_cw(rows, cols)]
        else:
            coords = [(rows - 1 - c, r) for r, c in base_cw(cols, rows)]
    else:
        # CCW from TL is transpose of CW from TL!
        if corner == 0:
            coords = [(c, r) for r, c in base_cw(cols, rows)]
        elif corner == 1:
            coords = [(r, cols - 1 - c) for r, c in base_cw(rows, cols)]
        elif corner == 2:
            coords = [(rows - 1 - c, cols - 1 - r) for r, c in base_cw(cols, rows)]
        else:
            coords = [(rows - 1 - r, c) for r, c in base_cw(rows, cols)]

    return [r * cols + c for r, c in coords]


def apply_perm(s: str, perm: list, inverse: bool = False) -> str:
    if not inverse:
        return "".join(s[i] for i in perm)
    out = [""] * len(s)
    for pos, idx in enumerate(perm):
        out[idx] = s[pos]
    return "".join(out)


def bin_to_ascii(bits: str) -> tuple:
    chars = []
    for i in range(0, len(bits) - 7, 8):
        v = int(bits[i : i + 8], 2)
        chars.append(chr(v) if 32 <= v <= 126 else ".")
    txt = "".join(chars)
    alpha = sum(1 for ch in txt if "a" <= ch <= "z" or "A" <= ch <= "Z" or ch == " ")
    return alpha / max(1, len(txt)), txt


def tokenize_2esc(s: str, e1: str, e2: str) -> list:
    t, i = [], 0
    while i < len(s):
        if s[i] in (e1, e2) and i + 1 < len(s):
            t.append(s[i : i + 2])
            i += 2
        else:
            t.append(s[i])
            i += 1
    return t


def token_ic(toks: list) -> tuple:
    cnt = Counter(toks)
    n = len(toks)
    ic = sum(v * (v - 1) for v in cnt.values()) / max(1, n * (n - 1))
    return ic, len(cnt), n


def main():
    t0 = time.time()
    print("Hola jahm1997!")

    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, agda, cfob, p3, p4 = raw.split("z")
    dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]
    # abba2 esta al inicio de p4
    abba2 = p4[:40]

    # 1) Control positivo binario (abba1 -> matrixsumlist, abba2 -> enter)
    _, dec_a1 = bin_to_ascii(abba1.replace("a", "0").replace("b", "1"))
    _, dec_a2 = bin_to_ascii(abba2.replace("a", "0").replace("b", "1"))
    assert dec_a1 == "matrixsumlist" and dec_a2 == "enter"
    print(f"[OK] Control positivo binario: abba1='{dec_a1}', abba2='{dec_a2}'")

    # 2) Control positivo espiral 19x30
    ctrl_str = "".join(chr(ord("a") + (i % 9)) for i in range(570))
    p_test = spiral_indices(19, 30, corner=2, cw=False)
    scrambled = apply_perm(ctrl_str, p_test, inverse=False)
    recovered = apply_perm(scrambled, p_test, inverse=True)
    assert recovered == ctrl_str and len(set(p_test)) == 570
    print("[OK] Control positivo espiral 19x30 verificado (570 indices unicos, inversion exacta)")

    targets = [
        ("dbbi", dbbi, "b", "e", [(7, 13), (13, 7)]),
        ("faed", faed, "g", "i", [(19, 30), (30, 19), (15, 38), (38, 15), (10, 57), (57, 10)]),
    ]

    best_ascii = []
    best_ic = []
    seen_perms = set()

    for name, s, e1, e2, dims in targets:
        for R, C in dims:
            for corner in range(4):
                for cw in (True, False):
                    base_p = spiral_indices(R, C, corner=corner, cw=cw)
                    for rev_dir, p in [("in", base_p), ("out", base_p[::-1])]:
                        for inv in (False, True):
                            cand = apply_perm(s, p, inverse=inv)
                            if cand in seen_perms:
                                continue
                            seen_perms.add(cand)
                            label = f"{R}x{C}_c{corner}_{'CW' if cw else 'CCW'}_{rev_dir}_inv{int(inv)}"

                            # A) Binario primos {b,c,e,g}
                            b1 = "".join("1" if ch in "bceg" else "0" for ch in cand)
                            b0 = "".join("0" if ch in "bceg" else "1" for ch in cand)
                            for bname, bits in [("p1", b1), ("p0", b0)]:
                                for off in range(8):
                                    ratio, txt = bin_to_ascii(bits[off:])
                                    if ratio >= 0.72:
                                        best_ascii.append((ratio, name, f"{label}+{bname}@off{off}", txt[:55]))

                            # B) IC de tokens con escapes (e1, e2)
                            tk = tokenize_2esc(cand, e1, e2)
                            ic, uniq, n_tk = token_ic(tk)
                            best_ic.append((ic, uniq, n_tk, name, label, cand[:36]))

    best_ascii.sort(reverse=True)
    print(f"\nTop 8 salidas binarias de primos {{b,c,e,g}} en espiral [>=0.72 alpha: {len(best_ascii)}]:")
    for ratio, name, label, txt in best_ascii[:8]:
        print(f"  alpha={ratio:.2f} | {name:4s} | {label:32s} -> '{txt}'")

    best_ic.sort(reverse=True)
    print("\nTop 8 lecturas en espiral por IC de tokens (escapes b,e / g,i):")
    for ic, uniq, n_tk, name, label, prev in best_ic[:8]:
        print(f"  IC={ic:.5f} | uniq={uniq:2d} | n_tok={n_tk:3d} | {name:4s} | {label:28s} -> '{prev}'")

    print(f"\nVariantes unicas evaluadas: {len(seen_perms)} | Tiempo: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
