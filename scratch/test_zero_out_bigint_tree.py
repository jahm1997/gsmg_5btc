import json
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]
agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
cfob = "cfobfdhgdobdgooiigdocdaoofidh"

def solve_zero_out_bigint(s: str, zero_candidates: set, base_offset: int = 1, charset_mode: str = "lower", max_nodes: int = 200000):
    """
    Left-to-right exact branch-and-bound solver for BigInt decimal -> bytes ASCII.
    Any character in `zero_candidates` can EITHER stay as its digit OR be zeroed out ('0').
    Because [prefix * 10^rem, (prefix+1)*10^rem - 1] tightly bounds the leading bytes,
    any byte whose min and max values agree is IMMEDIATELY verified against the allowed ASCII charset!
    """
    n = len(s)
    if charset_mode == "lower":
        allowed = set(range(ord('a'), ord('z') + 1))
    elif charset_mode == "alnum_space":
        allowed = set(range(ord('a'), ord('z') + 1)) | set(range(ord('A'), ord('Z') + 1)) | set(range(ord('0'), ord('9') + 1)) | {32, 10, 13, 46, 44, 45, 95, 58, 47}
    else:  # full printable ASCII
        allowed = set(range(32, 127)) | {10, 13}

    pow10 = [10 ** k for k in range(n + 1)]
    # Precompute byte length range for the full n-digit number
    max_num = 10 ** n - 1
    min_num = 10 ** (n - 1)
    # Wait: if leading digit could be 0, byte length could be slightly smaller; handle dynamically!
    
    nodes = 0
    best_depth = 0
    best_sample = b""
    solutions = []

    def dfs(pos: int, val: int, confirmed_bytes: int):
        nonlocal nodes, best_depth, best_sample
        nodes += 1
        if nodes > max_nodes or len(solutions) >= 5:
            return
        if pos == n:
            if val == 0:
                return
            blen = (val.bit_length() + 7) // 8
            bs = val.to_bytes(blen, "big")
            if all(b in allowed for b in bs):
                solutions.append(bs)
            return

        ch = s[pos]
        d_orig = ord(ch) - ord('a') + base_offset
        opts = [d_orig]
        if ch in zero_candidates and d_orig != 0:
            opts.append(0)

        rem = n - 1 - pos
        p10 = pow10[rem]

        for d in opts:
            nv = val * 10 + d
            if nv == 0 and pos == 0:
                # Could have leading zero(s) — allow if needed, skip pruning until nonzero
                dfs(pos + 1, nv, 0)
                continue
            lo = nv * p10
            hi = (nv + 1) * p10 - 1
            lo_len = (lo.bit_length() + 7) // 8 if lo > 0 else 1
            hi_len = (hi.bit_length() + 7) // 8 if hi > 0 else 1
            if lo_len == hi_len:
                # Compare leading bytes of lo and hi
                b_lo = lo.to_bytes(lo_len, "big")
                b_hi = hi.to_bytes(hi_len, "big")
                # Find longest common prefix of bytes
                ok = True
                k = confirmed_bytes
                while k < lo_len and b_lo[k] == b_hi[k]:
                    if b_lo[k] not in allowed:
                        ok = False
                        break
                    k += 1
                if not ok:
                    continue
                if k > best_depth:
                    best_depth = k
                    best_sample = b_lo[:k]
                dfs(pos + 1, nv, k)
            else:
                # Byte length still straddles a power-of-256 boundary, continue without pruning
                dfs(pos + 1, nv, 0)

    dfs(0, 0, 0)
    return solutions, best_depth, best_sample, nodes

# 1. POSITIVE CONTROL on agda and cfob (replace 'o' with 'g' in agda, and 'o' with 'b' in cfob!)
print("=== CONTROLES POSITIVOS (agda con o->g, cfob con o->b) ===")
agda_masked = agda.replace("o", "g")
sol_a, bd_a, bs_a, nd_a = solve_zero_out_bigint(agda_masked, {"g"}, base_offset=1, charset_mode="lower")
print(f"agda(o->g) -> sols={sol_a}, nodes={nd_a}")
assert b"lastwordsbeforearchichoice" in sol_a

cfob_masked = cfob.replace("o", "b")
sol_c, bd_c, bs_c, nd_c = solve_zero_out_bigint(cfob_masked, {"b"}, base_offset=1, charset_mode="lower")
print(f"cfob(o->b) -> sols={sol_c}, nodes={nd_c}")
assert b"thispassword" in sol_c
print("[PASS] Controles positivos 100% recuperados!\n")

# 2. TEST FAED: zero_candidates = {'g'}, then each single letter a..i, then {'g','i'}, then primes {'b','c','e','g'}!
print("=== TEST FAED (570 chars): ZERO-OUT BRANCH & BOUND ===")
for lbl, zset, off, cmode in [
    ("faed z={'g'} off=1 lower", {"g"}, 1, "lower"),
    ("faed z={'g'} off=1 printable", {"g"}, 1, "printable"),
    ("faed z={'g','i'} off=1 lower", {"g", "i"}, 1, "lower"),
    ("faed z={'g','e'} off=1 lower", {"g", "e"}, 1, "lower"),
    ("faed z={'g','i','e'} off=1 lower", {"g", "i", "e"}, 1, "lower"),
    ("faed z=primes{'b','c','e','g'} off=1 lower", {"b", "c", "e", "g"}, 1, "lower"),
    ("faed REV z={'g'} off=1 lower", {"g"}, 1, "lower"),
]:
    target = faed[::-1] if "REV" in lbl else faed
    sols, bd, bs, nd = solve_zero_out_bigint(target, zset, base_offset=off, charset_mode=cmode, max_nodes=100000)
    print(f"  {lbl:42s} -> sols={len(sols)}, max_bytes={bd:3d}, sample={bs[:40]!r}, nodes={nd}")

# Test ALL single letters on faed (off=1 and off=0, lower & printable)
print("\n  Single-letter zero-out scan on faed (off=1, printable):")
for ch in "abcdefghi":
    sols, bd, bs, nd = solve_zero_out_bigint(faed, {ch}, base_offset=1, charset_mode="printable", max_nodes=50000)
    if bd >= 6 or sols:
        print(f"    z={{{ch}}}: sols={len(sols)}, max_bytes={bd:3d}, sample={bs[:40]!r}, nodes={nd}")

# 3. TEST DBBI: zero_candidates = {'b'}, {'e'}, {'b','e'}, primes {'b','c','e','g'}, ALL single letters, ALL pairs!
print("\n=== TEST DBBI (91 chars): ZERO-OUT BRANCH & BOUND ===")
for lbl, zset, off, cmode in [
    ("dbbi z={'b'} off=1 lower", {"b"}, 1, "lower"),
    ("dbbi z={'b'} off=1 printable", {"b"}, 1, "printable"),
    ("dbbi z={'e'} off=1 printable", {"e"}, 1, "printable"),
    ("dbbi z={'b','e'} off=1 lower", {"b", "e"}, 1, "lower"),
    ("dbbi z={'b','e'} off=1 printable", {"b", "e"}, 1, "printable"),
    ("dbbi z={'b','e','f'} off=1 lower", {"b", "e", "f"}, 1, "lower"),
    ("dbbi z=primes{'b','c','e','g'} off=1 lower", {"b", "c", "e", "g"}, 1, "lower"),
    ("dbbi z=primes{'b','c','e','g'} off=1 print", {"b", "c", "e", "g"}, 1, "printable"),
    ("dbbi REV z={'b','e'} off=1 lower", {"b", "e"}, 1, "lower"),
    ("dbbi REV z={'b','e'} off=1 printable", {"b", "e"}, 1, "printable"),
]:
    target = dbbi[::-1] if "REV" in lbl else dbbi
    sols, bd, bs, nd = solve_zero_out_bigint(target, zset, base_offset=off, charset_mode=cmode, max_nodes=150000)
    print(f"  {lbl:42s} -> sols={len(sols)}, max_bytes={bd:3d}, sample={bs[:40]!r}, nodes={nd}")

# Also test ALL 9 single letters + ALL 36 pairs on dbbi (lower)
print("\n  Exhaustive all 36 pairs on dbbi (off=1, lower):")
alpha = "abcdefghi"
for i in range(9):
    for j in range(i, 9):
        zset = {alpha[i], alpha[j]}
        sols, bd, bs, nd = solve_zero_out_bigint(dbbi, zset, base_offset=1, charset_mode="lower", max_nodes=30000)
        if bd >= 8 or sols:
            print(f"    z={sorted(zset)}: sols={len(sols)}, max_bytes={bd:3d}, sample={bs[:40]!r}, nodes={nd}")
