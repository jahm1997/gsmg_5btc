import json
import random
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]

def find_close_repeats(s, min_len=3, max_dist=30):
    hits = []
    n = len(s)
    for L in range(min_len, 8):
        for i in range(n - L):
            sub = s[i:i+L]
            for j in range(i + L, min(n - L + 1, i + L + max_dist)):
                if s[j:j+L] == sub:
                    hits.append((L, i, j, j - i, sub))
    return hits

print("=== 1. REPETICIONES CERCANAS (dist <= 20) EN FAED (len >= 4) ===")
reps_f = find_close_repeats(faed, min_len=4, max_dist=20)
for L, i, j, d, sub in sorted(reps_f, key=lambda x: (-x[0], x[3], x[1])):
    ctx = faed[max(0, i-4):min(len(faed), j+L+4)]
    print(f"  L={L} dist={d:2d} [{i:3d} & {j:3d}] '{sub}' | ctx: {ctx}")

print("\n=== 2. REPETICIONES CERCANAS (dist <= 20) EN DBBI (len >= 3) ===")
reps_d = find_close_repeats(dbbi, min_len=3, max_dist=20)
for L, i, j, d, sub in sorted(reps_d, key=lambda x: (-x[0], x[3], x[1])):
    ctx = dbbi[max(0, i-3):min(len(dbbi), j+L+3)]
    print(f"  L={L} dist={d:2d} [{i:2d} & {j:2d}] '{sub}' | ctx: {ctx}")

# 3. Monte Carlo exact p-value for tandem repeats of len >= 4 AND close repeats (dist <= 15) in FAED!
def count_tandems(s, L=4):
    return sum(1 for i in range(len(s) - 2*L + 1) if s[i:i+L] == s[i+L:i+2*L])

def count_close4(s, max_d=15):
    c = 0
    for i in range(len(s) - 4):
        sub = s[i:i+4]
        for j in range(i + 4, min(len(s) - 3, i + 4 + max_d)):
            if s[j:j+4] == sub:
                c += 1
    return c

real_t4 = count_tandems(faed, 4)
real_t3 = count_tandems(faed, 3)
real_c4 = count_close4(faed, 15)
print(f"\n=== 3. MONTE CARLO (5,000 SHUFFLES DE FAED) ===")
print(f"REAL faed: tandems(L=4)={real_t4}, tandems(L=3)={real_t3}, close4(gap<=15)={real_c4}")

rng = random.Random(1337)
fl = list(faed)
ge_t4 = ge_t3 = ge_c4 = 0
sum_t4 = sum_t3 = sum_c4 = 0
N_SIM = 5000
for _ in range(N_SIM):
    rng.shuffle(fl)
    sh = "".join(fl)
    t4 = count_tandems(sh, 4)
    t3 = count_tandems(sh, 3)
    c4 = count_close4(sh, 15)
    sum_t4 += t4; sum_t3 += t3; sum_c4 += c4
    if t4 >= real_t4: ge_t4 += 1
    if t3 >= real_t3: ge_t3 += 1
    if c4 >= real_c4: ge_c4 += 1

print(f"SHUFFLED mean: tandems(L=4)={sum_t4/N_SIM:.3f} (p={ge_t4/N_SIM:.5f})")
print(f"SHUFFLED mean: tandems(L=3)={sum_t3/N_SIM:.3f} (p={ge_t3/N_SIM:.5f})")
print(f"SHUFFLED mean: close4(gap<=15)={sum_c4/N_SIM:.3f} (p={ge_c4/N_SIM:.5f})")

# 4. Same Monte Carlo for DBBI!
real_dt3 = count_tandems(dbbi, 3)
real_dt2 = count_tandems(dbbi, 2)
real_dc3 = sum(1 for i in range(len(dbbi)-3) for j in range(i+3, min(len(dbbi)-2, i+18)) if dbbi[i:i+3]==dbbi[j:j+3])
dl = list(dbbi)
ge_dt3 = ge_dt2 = ge_dc3 = 0
sum_dt3 = sum_dt2 = sum_dc3 = 0
for _ in range(N_SIM):
    rng.shuffle(dl)
    sh = "".join(dl)
    t3 = count_tandems(sh, 3)
    t2 = count_tandems(sh, 2)
    c3 = sum(1 for i in range(len(sh)-3) for j in range(i+3, min(len(sh)-2, i+18)) if sh[i:i+3]==sh[j:j+3])
    sum_dt3 += t3; sum_dt2 += t2; sum_dc3 += c3
    if t3 >= real_dt3: ge_dt3 += 1
    if t2 >= real_dt2: ge_dt2 += 1
    if c3 >= real_dc3: ge_dc3 += 1
print(f"\n=== 4. MONTE CARLO (5,000 SHUFFLES DE DBBI) ===")
print(f"REAL dbbi: tandems(L=3)={real_dt3} (mean={sum_dt3/N_SIM:.3f}, p={ge_dt3/N_SIM:.4f})")
print(f"REAL dbbi: tandems(L=2)={real_dt2} (mean={sum_dt2/N_SIM:.3f}, p={ge_dt2/N_SIM:.4f})")
print(f"REAL dbbi: close3(gap<=15)={real_dc3} (mean={sum_dc3/N_SIM:.3f}, p={ge_dc3/N_SIM:.4f})")

# 5. Check ALL 5-gram repeats anywhere in faed and ALL 4-gram repeats anywhere in dbbi
print("\n=== 5. TODOS LOS 5-GRAMAS REPETIDOS EN FAED ===")
seen5 = {}
for i in range(len(faed) - 4):
    seen5.setdefault(faed[i:i+5], []).append(i)
for k, v in sorted(seen5.items()):
    if len(v) >= 2:
        print(f"  '{k}' at {v} (diffs={[v[j+1]-v[j] for j in range(len(v)-1)]})")
