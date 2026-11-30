import json
import math
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]

def solve_zero_out_mapped(s: str, digit_map: dict, zero_candidates: set, allowed: set, max_nodes: int = 30000):
    n = len(s)
    pow10 = [10 ** k for k in range(n + 1)]
    nodes = 0
    best_depth = 0
    best_sample = b""
    sols = []

    def dfs(pos, val, conf):
        nonlocal nodes, best_depth, best_sample
        nodes += 1
        if nodes > max_nodes or len(sols) >= 2:
            return
        if pos == n:
            if val == 0: return
            blen = (val.bit_length() + 7) // 8
            bs = val.to_bytes(blen, "big")
            if all(b in allowed for b in bs):
                sols.append(bs)
            return
        ch = s[pos]
        d0 = digit_map[ch]
        opts = [d0]
        if ch in zero_candidates and d0 != 0:
            opts.append(0)
        p10 = pow10[n - 1 - pos]
        for d in opts:
            nv = val * 10 + d
            if nv == 0 and pos == 0:
                dfs(pos + 1, nv, 0)
                continue
            lo = nv * p10
            hi = (nv + 1) * p10 - 1
            ll = (lo.bit_length() + 7) // 8 if lo > 0 else 1
            hl = (hi.bit_length() + 7) // 8 if hi > 0 else 1
            if ll == hl:
                blo = lo.to_bytes(ll, "big")
                bhi = hi.to_bytes(hl, "big")
                k = conf
                ok = True
                while k < ll and blo[k] == bhi[k]:
                    if blo[k] not in allowed:
                        ok = False
                        break
                    k += 1
                if not ok:
                    continue
                if k > best_depth:
                    best_depth = k
                    best_sample = blo[:k]
                dfs(pos + 1, nv, k)
            else:
                dfs(pos + 1, nv, 0)

    dfs(0, 0, 0)
    return sols, best_depth, best_sample, nodes

alpha = "abcdefghi"
lower = set(range(ord('a'), ord('z') + 1))

print("=== 1. BARRIDO DE TODOS LOS SHIFTS Y COMPLEMENTOS DE DIGITOS (BIGINT ZERO-OUT) ===")
for name, raw_s, zsets in [
    ("faed", faed, [{"g"}, {"g", "i"}]),
    ("faed_rev", faed[::-1], [{"g"}, {"g", "i"}]),
    ("dbbi", dbbi, [{"b"}, {"b", "e"}]),
    ("dbbi_rev", dbbi[::-1], [{"b"}, {"b", "e"}]),
]:
    best_all = (0, "", b"")
    for shift in range(10):
        for rev_map in (False, True):
            mp = {}
            for idx, ch in enumerate(alpha):
                val = (9 - idx + shift) % 10 if rev_map else (idx + shift) % 10
                mp[ch] = val
            for zs in zsets:
                sols, bd, bs, nd = solve_zero_out_mapped(raw_s, mp, zs, lower, max_nodes=15000)
                if bd > best_all[0] or sols:
                    best_all = (bd, f"shift={shift} rev={rev_map} z={sorted(zs)} sols={len(sols)}", bs)
                if sols:
                    print(f"  [HIT!!] {name} shift={shift} rev={rev_map} z={sorted(zs)}: {sols[0][:60]!r}")
    print(f"  {name:10s}: max_lower_bytes={best_all[0]:2d} ({best_all[1]}) sample={best_all[2][:30]!r}")

print("\n=== 2. TEST DE HOMOGENEIDAD INTERNA EN FAED (VENTANAS Y CHUNKS) ===")
# Check if faed has internal blocks with DIFFERENT frequency profiles (like dbbi vs faed!)
for chunks in (2, 3, 5, 6, 10, 15, 19):
    sz = len(faed) // chunks
    obs = [[Counter(faed[i*sz:(i+1)*sz])[ch] for ch in alpha] for i in range(chunks)]
    N = len(faed)
    col_sums = [sum(obs[r][j] for r in range(chunks)) for j in range(9)]
    chi2 = 0.0
    for r in range(chunks):
        for j in range(9):
            exp = sz * col_sums[j] / N
            if exp > 0:
                chi2 += (obs[r][j] - exp) ** 2 / exp
    df = (chunks - 1) * 8
    z = (chi2 - df) / math.sqrt(2 * df)
    print(f"  faed split into {chunks:2d} blocks of {sz:3d}: homogeneity chi2={chi2:6.2f} (df={df:3d}, z={z:+.2f})")

# Print block-by-block top letters for chunks=3 and chunks=6
print("\n  faed en 6 bloques de 95 chars (conteo de 'g', 'i', 'e', 'b'):")
for i in range(6):
    seg = faed[i*95:(i+1)*95]
    c = Counter(seg)
    print(f"    bloque {i} [{i*95:3d}..{(i+1)*95-1:3d}]: g={c['g']:2d}, i={c['i']:2d}, e={c['e']:2d}, b={c['b']:2d}, a={c['a']:2d}, h={c['h']:2d}, f={c['f']:2d}, c={c['c']:2d}, d={c['d']:2d}")

print("\n=== 3. CHEQUEO DE POSICIÓN DE 'g' EN FAED Y 'b','e' EN DBBI (¿ESTÁN AGRUPADOS O ESPACIADOS?) ===")
g_pos = [i for i, ch in enumerate(faed) if ch == 'g']
g_gaps = [g_pos[i+1] - g_pos[i] for i in range(len(g_pos)-1)]
print(f"faed 'g' (n={len(g_pos)}): gaps Counter top 10 = {Counter(g_gaps).most_common(10)}")
print(f"  'gg' count = {g_gaps.count(1)} (expected if iid = {len(g_pos)*107/570:.1f})")

b_pos = [i for i, ch in enumerate(dbbi) if ch == 'b']
b_gaps = [b_pos[i+1] - b_pos[i] for i in range(len(b_pos)-1)]
print(f"dbbi 'b' (n={len(b_pos)}): gaps Counter = {Counter(b_gaps).most_common(10)}")
print(f"  'bb' count = {b_gaps.count(1)} (expected if iid = {len(b_pos)*25/91:.1f})")
