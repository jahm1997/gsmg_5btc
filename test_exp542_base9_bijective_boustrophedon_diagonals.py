"""
Exp 542: Base-9 estandar, Base-9 biyectiva ({1..9} sin 0) y lecturas geometricas
nuevas (boustrofedon filas/columnas, diagonales, bloques 7/13/14/19/23/29) sobre
dbbi (91) y faed (570).
1) Controles positivos obligatorios: Base-9 estandar y Base-9 biyectiva recuperadas al 100%.
2) Evaluacion pura de decodificacion Base-9/biyectiva -> hex -> ASCII y medicion de IC de tokens.
"""

import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def to_base9(n: int) -> str:
    if n == 0:
        return "0"
    digs = []
    while n > 0:
        digs.append(str(n % 9))
        n //= 9
    return "".join(reversed(digs))


def to_bijective_base9(n: int) -> str:
    digs = []
    while n > 0:
        n, rem = divmod(n - 1, 9)
        digs.append(str(rem + 1))
    return "".join(reversed(digs))


def from_bijective_base9(s: str, dmap: dict) -> int:
    val = 0
    for ch in s:
        val = val * 9 + dmap[ch]
    return val


def int_to_ascii_score(val: int) -> tuple:
    if val <= 0:
        return 0.0, 0.0, ""
    hx = hex(val)[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    raw = bytes.fromhex(hx)
    pr = sum(1 for b in raw if 32 <= b <= 126) / len(raw)
    al = sum(1 for b in raw if 97 <= b <= 122) / len(raw)
    txt = "".join(chr(b) if 32 <= b <= 126 else "." for b in raw)
    return pr, al, txt


def geom_reads(s: str, R: int, C: int) -> list:
    out = []
    # Boustrophedon por filas (zigzag horizontal)
    bf = []
    for r in range(R):
        row = s[r * C : (r + 1) * C]
        bf.append(row if r % 2 == 0 else row[::-1])
    out.append((f"boust_row_{R}x{C}", "".join(bf)))

    # Boustrophedon por columnas (zigzag vertical)
    bc = []
    for c in range(C):
        col = [s[r * C + c] for r in range(R)]
        if c % 2 == 1:
            col.reverse()
        bc.extend(col)
    out.append((f"boust_col_{R}x{C}", "".join(bc)))

    # Diagonales desde TL (r+c = d)
    d1 = []
    for d in range(R + C - 1):
        for r in range(max(0, d - C + 1), min(R, d + 1)):
            c = d - r
            d1.append(s[r * C + c])
    out.append((f"diag_TL_{R}x{C}", "".join(d1)))

    # Diagonales zigzag (snake diagonals)
    d2 = []
    for d in range(R + C - 1):
        pts = [(r, d - r) for r in range(max(0, d - C + 1), min(R, d + 1))]
        if d % 2 == 1:
            pts.reverse()
        for r, c in pts:
            d2.append(s[r * C + c])
    out.append((f"diag_zig_{R}x{C}", "".join(d2)))
    return out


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

    # 1) Controles positivos Base-9 estandar y Base-9 biyectiva
    pt = b"thesecretpasswordisinside36bytes!!!"
    val_pt = int(pt.hex(), 16)
    s_b9 = to_base9(val_pt)
    pr9, _, t9 = int_to_ascii_score(int(s_b9, 9))
    assert pr9 == 1.0 and t9 == pt.decode()

    s_bij = to_bijective_base9(val_pt)
    assert "0" not in s_bij
    dmap_id = {str(i): i for i in range(1, 10)}
    pr_bij, _, t_bij = int_to_ascii_score(from_bijective_base9(s_bij, dmap_id))
    assert pr_bij == 1.0 and t_bij == pt.decode()
    print(f"[OK] Controles positivos Base-9 (len={len(s_b9)}) y Base-9 biyectiva (len={len(s_bij)}, sin '0') verificados")

    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, _, _, _, _ = raw.split("z")
    dbbi, faed = p0[:91], p0[195:]

    # Mapas de digitos 0..8 y 1..9
    maps_08 = [
        ("0..8", {c: i for i, c in enumerate("abcdefghi")}),
        ("8..0", {c: 8 - i for i, c in enumerate("abcdefghi")}),
    ]
    for sh in range(1, 9):
        maps_08.append((f"sh{sh}_08", {c: (i + sh) % 9 for i, c in enumerate("abcdefghi")}))

    maps_19 = [
        ("1..9", {c: i + 1 for i, c in enumerate("abcdefghi")}),
        ("9..1", {c: 9 - i for i, c in enumerate("abcdefghi")}),
    ]
    for sh in range(1, 9):
        maps_19.append((f"sh{sh}_19", {c: ((i + sh) % 9) + 1 for i, c in enumerate("abcdefghi")}))

    best_ascii = []
    best_ic = []
    num_evals = 0

    for name, s, e1, e2, dims in [
        ("dbbi", dbbi, "b", "e", [(7, 13), (13, 7)]),
        ("faed", faed, "g", "i", [(19, 30), (30, 19), (15, 38), (38, 15), (10, 57), (57, 10)]),
    ]:
        seqs = [("direct", s), ("rev", s[::-1])]
        for R, C in dims:
            for lbl, gs in geom_reads(s, R, C):
                seqs.append((lbl, gs))
                seqs.append((lbl + "_rev", gs[::-1]))
        for bsz in (7, 13, 14, 19, 23, 29):
            blk_rev = "".join(s[i : i + bsz][::-1] for i in range(0, len(s), bsz))
            seqs.append((f"blkrev_{bsz}", blk_rev))

        seen_seq = set()
        for lbl, sq in seqs:
            if sq in seen_seq:
                continue
            seen_seq.add(sq)

            tk = tokenize_2esc(sq, e1, e2)
            ic, uniq, n_tk = token_ic(tk)
            best_ic.append((ic, uniq, n_tk, name, lbl, sq[:36]))

            for mlbl, mp in maps_08:
                val = 0
                for ch in sq:
                    val = val * 9 + mp[ch]
                num_evals += 1
                pr, al, txt = int_to_ascii_score(val)
                if pr >= 0.70 or al >= 0.50:
                    best_ascii.append((pr + al, pr, al, name, f"B9_{lbl}+{mlbl}", txt[:60]))

            for mlbl, mp in maps_19:
                val = from_bijective_base9(sq, mp)
                num_evals += 1
                pr, al, txt = int_to_ascii_score(val)
                if pr >= 0.70 or al >= 0.50:
                    best_ascii.append((pr + al, pr, al, name, f"BIJ9_{lbl}+{mlbl}", txt[:60]))

    best_ascii.sort(reverse=True)
    print(f"\nEvaluaciones Base-9 / Biyectiva-9: {num_evals} | Sobre umbral ASCII: {len(best_ascii)}")
    for _, pr, al, name, lbl, txt in best_ascii[:10]:
        print(f"  pr={pr:.2f} al={al:.2f} | {name:4s} | {lbl:32s} -> '{txt}'")

    best_ic.sort(reverse=True)
    print("\nTop 8 lecturas geometricas por IC de tokens:")
    for ic, uniq, n_tk, name, lbl, prev in best_ic[:8]:
        print(f"  IC={ic:.5f} | uniq={uniq:2d} | n_tok={n_tk:3d} | {name:4s} | {lbl:26s} -> '{prev}'")

    print(f"\nTiempo total: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
