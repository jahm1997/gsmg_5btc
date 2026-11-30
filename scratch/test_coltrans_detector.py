import json
import math
import random
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]
mono = (BASE / "architect_full_monologue.txt").read_text(encoding="utf-8", errors="ignore").strip().upper()
alpha = "abcdefghi"

def encode_vic9(text, top="ESTONIA", esc1="g", esc2="i"):
    top_slots = [c for c in alpha if c not in (esc1, esc2)]
    rest = [c for c in "ABCDEFGHIKLMNOPQRSTUVWXYZ" if c not in top]
    mp = {}
    for ch, sym in zip(top, top_slots): mp[ch] = sym
    for ch, sym in zip(rest[:9], alpha): mp[ch] = esc1 + sym
    for ch, sym in zip(rest[9:18], alpha): mp[ch] = esc2 + sym
    mp["J"] = mp["I"]
    return "".join(mp[c] for c in text if c in mp)

def col_transpose(s, key_order):
    w = len(key_order)
    cols = [s[i::w] for i in range(w)]
    return "".join(cols[k] for k in key_order)

def pair_mi(col_a, col_b):
    """Exact log-likelihood ratio G-test / mutual information between aligned columns."""
    m = min(len(col_a), len(col_b))
    if m < 10:
        return 0.0
    bg = Counter((col_a[i], col_b[i]) for i in range(m))
    ca = Counter(col_a[:m])
    cb = Counter(col_b[:m])
    mi = 0.0
    for (x, y), cnt in bg.items():
        p_xy = cnt / m
        p_x = ca[x] / m
        p_y = cb[y] / m
        mi += p_xy * math.log2(p_xy / (p_x * p_y))
    return 2.0 * m * math.log(2) * mi  # G-statistic (~chi2 with df=64)

def split_columns(s, w, equal_only=False):
    """Split ciphertext s into w columns (handling uneven lengths conservatively by taking floor height)."""
    n = len(s)
    q, r = divmod(n, w)
    if equal_only and r != 0:
        return None
    # If r == 0, every column has exact length q!
    if r == 0:
        return [s[i*q:(i+1)*q] for i in range(w)]
    # If r != 0, we don't know which columns have length q+1, so test uniform-stride fallback (approximate)
    # Better: check exact column slicing assuming first r columns are long OR last r columns are long
    cols_first = []
    pos = 0
    for i in range(w):
        L = q + (1 if i < r else 0)
        cols_first.append(s[pos:pos+L])
        pos += L
    return cols_first

def score_width(s, w, exact_only=False):
    cols = split_columns(s, w, equal_only=exact_only)
    if not cols or len(cols[0]) < 12:
        return None
    # Compute pairwise G-stat for all ordered pairs (i != j)
    # Under true columnar transposition, each column i has ONE true successor j with HIGH G-stat!
    best_per_col = []
    best_pairs = []
    for i in range(w):
        row_scores = []
        for j in range(w):
            if i == j: continue
            g = pair_mi(cols[i], cols[j])
            row_scores.append((g, i, j))
        row_scores.sort(reverse=True)
        best_per_col.append(row_scores[0][0])
        best_pairs.append(row_scores[0])
    # Also compute baseline (mean of all non-top pairs)
    all_g = [pair_mi(cols[i], cols[j]) for i in range(w) for j in range(w) if i != j]
    mean_g = sum(all_g) / len(all_g)
    std_g = math.sqrt(sum((x - mean_g)**2 for x in all_g) / len(all_g)) + 1e-9
    # Measure excess of top-1 per column over mean
    avg_top = sum(best_per_col) / len(best_per_col)
    max_g = max(best_per_col)
    z_top = (avg_top - mean_g) / std_g
    return (z_top, max_g, avg_top, mean_g, sorted(best_pairs, reverse=True)[:4])

# POSITIVE CONTROLS FIRST!
eng = "".join(c for c in mono if c.isalpha())[:436]
vic9 = encode_vic9(eng)[:570]
ct_w10 = col_transpose(vic9, [3, 7, 1, 9, 0, 5, 2, 8, 4, 6])
ct_w15 = col_transpose(vic9, [5, 12, 0, 8, 3, 14, 1, 10, 6, 2, 13, 4, 9, 11, 7])
ct_w6  = col_transpose(vic9, [4, 1, 5, 0, 3, 2])

print("=== CONTROL POSITIVO 1: VIC9(Eng) + ColTrans(W=10, exacto 570=10x57) ===")
for w in [5, 6, 10, 15, 19, 30]:
    r = score_width(ct_w10, w, exact_only=True)
    if r: print(f"  W={w:2d}: z_top={r[0]:+.2f}, max_G={r[1]:6.1f}, avg_top={r[2]:6.1f}, mean_G={r[3]:6.1f}")

print("\n=== CONTROL POSITIVO 2: VIC9(Eng) + ColTrans(W=15, exacto 570=15x38) ===")
for w in [5, 6, 10, 15, 19, 30]:
    r = score_width(ct_w15, w, exact_only=True)
    if r: print(f"  W={w:2d}: z_top={r[0]:+.2f}, max_G={r[1]:6.1f}, avg_top={r[2]:6.1f}, mean_G={r[3]:6.1f}")

print("\n=== CONTROL POSITIVO 3: VIC9(Eng) + ColTrans(W=6, exacto 570=6x95) ===")
for w in [5, 6, 10, 15, 19, 30]:
    r = score_width(ct_w6, w, exact_only=True)
    if r: print(f"  W={w:2d}: z_top={r[0]:+.2f}, max_G={r[1]:6.1f}, avg_top={r[2]:6.1f}, mean_G={r[3]:6.1f}")

print("\n=== REAL FAED (570): TODOS LOS DIVISORES EXACTOS DE 570 (3, 5, 6, 10, 15, 19, 30, 38) ===")
for w in [3, 5, 6, 10, 15, 19, 30, 38]:
    r = score_width(faed, w, exact_only=True)
    if r: print(f"  W={w:2d}: z_top={r[0]:+.2f}, max_G={r[1]:6.1f}, avg_top={r[2]:6.1f}, mean_G={r[3]:6.1f}")

print("\n=== REAL FAED (570): TODOS LOS ANCHOS W=3..35 (incluyendo no-divisores como 7, 13, 14, 23) ===")
all_w = []
for w in range(3, 36):
    r = score_width(faed, w, exact_only=False)
    if r: all_w.append((r[0], w, r[1], r[2], r[3]))
for zt, w, mg, at, mn in sorted(all_w, reverse=True)[:10]:
    print(f"  W={w:2d}: z_top={zt:+.2f}, max_G={mg:6.1f}, avg_top={at:6.1f}, mean_G={mn:6.1f}")

print("\n=== REAL DBBI (91 = 7x13): ANCHOS W=3..7 ===")
for w in [3, 4, 5, 6, 7]:
    r = score_width(dbbi, w, exact_only=False)
    if r: print(f"  W={w:2d}: z_top={r[0]:+.2f}, max_G={r[1]:6.1f}, avg_top={r[2]:6.1f}, mean_G={r[3]:6.1f}")

# Also test ROUTE / SPIRAL / BUSTROFEDON / REVERSE-ROWS on faed for exact rectangles (15x38, 19x30, 10x57, 6x95)
print("\n=== TEST TRANSPOSICIÓN DE RUTA (LEER POR COLUMNAS / ESPIRAL / SERPIENTE) EN FAED ===")
def m1_z(s):
    n = len(s)
    bg = Counter(s[i:i+2] for i in range(n-1))
    c1, c2 = Counter(s[:-1]), Counter(s[1:])
    mc = sum((bg[a+b] - c1[a]*c2[b]/(n-1))**2 / (c1[a]*c2[b]/(n-1)) for a in alpha for b in alpha if c1[a]*c2[b] > 0)
    return (mc - 64) / math.sqrt(128)

for rows, cols in [(6, 95), (95, 6), (10, 57), (57, 10), (15, 38), (38, 15), (19, 30), (30, 19), (5, 114), (114, 5), (3, 190), (190, 3), (2, 285), (285, 2)]:
    # Read by columns (standard transpose)
    t_col = "".join(faed[r*cols + c] for c in range(cols) for r in range(rows))
    # Boustrophedon (snake) by rows then read by cols
    grid = [faed[r*cols:(r+1)*cols] for r in range(rows)]
    t_snake = "".join(grid[r][c] if r % 2 == 0 else grid[r][cols-1-c] for c in range(cols) for r in range(rows))
    z1, z2 = m1_z(t_col), m1_z(t_snake)
    if abs(z1) > 1.8 or abs(z2) > 1.8:
        print(f"  {rows:3d}x{cols:3d}: col_read z={z1:+.2f}, snake z={z2:+.2f}")
print("  (Done route scan on all exact factorizations of 570)")
