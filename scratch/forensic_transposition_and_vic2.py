import json
import math
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]
abba1 = B["abba1"]
alpha = "abcdefghi"

def lag_mutual_info(s, max_lag):
    """Detects columnar/route transposition width W via lag-W Markov chi2 (9x9 table)."""
    n = len(s)
    results = []
    for lag in range(1, max_lag + 1):
        m = n - lag
        if m < 20:
            break
        bg = Counter((s[i], s[i + lag]) for i in range(m))
        c1 = Counter(s[:m])
        c2 = Counter(s[lag:])
        chi2 = 0.0
        for a in alpha:
            for b in alpha:
                exp = c1[a] * c2[b] / m
                if exp > 0:
                    chi2 += (bg[(a, b)] - exp) ** 2 / exp
        z = (chi2 - 64) / math.sqrt(128)
        results.append((z, lag, chi2))
    results.sort(reverse=True)
    return results

print("=== 1. DETECTOR DE TRANSPOSICIÓN POR INFORMACIÓN MUTUA LAG-W (9x9 CHI2) ===")
print("dbbi (len=91) top 10 lags:")
for z, lag, chi2 in lag_mutual_info(dbbi, 45)[:10]:
    print(f"  lag={lag:2d}: chi2={chi2:6.2f}, z={z:+.2f}")

print("\nfaed (len=570) top 15 lags:")
for z, lag, chi2 in lag_mutual_info(faed, 120)[:15]:
    print(f"  lag={lag:3d}: chi2={chi2:6.2f}, z={z:+.2f}")

# 2. Check specifically factors of 570 and 91 and puzzle numbers (7, 13, 14, 16, 19, 23, 24, 30, 38, 57, 95)
print("\nfaed lags en factores de 570 y números del puzzle:")
faed_lags = {lag: (z, chi2) for z, lag, chi2 in lag_mutual_info(faed, 120)}
for lag in [2, 3, 5, 6, 7, 10, 13, 14, 15, 16, 19, 23, 24, 30, 38, 57, 91, 95]:
    if lag in faed_lags:
        z, chi2 = faed_lags[lag]
        print(f"  lag={lag:3d}: chi2={chi2:6.2f}, z={z:+.2f}")

# 3. Check if faed (570) or dbbi (91) has ANY correlation with prime positions!
def is_prime(k):
    if k < 2: return False
    for d in range(2, int(k**0.5) + 1):
        if k % d == 0: return False
    return True

print("\n=== 2. AUDITORÍA ESTADÍSTICA: POSICIONES PRIMAS VS NO-PRIMAS EN FAED Y DBBI ===")
for name, s in [("dbbi", dbbi), ("faed", faed)]:
    for base_idx in (1, 0):
        p_chars = [c for i, c in enumerate(s) if is_prime(i + base_idx)]
        np_chars = [c for i, c in enumerate(s) if not is_prime(i + base_idx)]
        cp, cnp = Counter(p_chars), Counter(np_chars)
        # 2x9 contingency chi2: are prime positions distributed differently from non-prime?
        N = len(s)
        np_n, p_n = len(np_chars), len(p_chars)
        chi2 = 0.0
        for ch in alpha:
            tot = cp[ch] + cnp[ch]
            if tot > 0:
                chi2 += (cp[ch] - tot * p_n / N) ** 2 / (tot * p_n / N)
                chi2 += (cnp[ch] - tot * np_n / N) ** 2 / (tot * np_n / N)
        z = (chi2 - 8) / math.sqrt(16)
        print(f"  {name} ({base_idx}-based): primes={p_n}, non-primes={np_n}, chi2(df=8)={chi2:.2f} (z={z:+.2f})")
        if abs(z) > 1.5:
            print("    primes:", dict(sorted(cp.items())))

# 4. Check specifically the 104 prime chars of faed vs abba1 (104 bits)!
print("\n=== 3. AUDITORÍA MÁSCARA ABBA1 (104 BITS) SOBRE LOS 104 PRIMOS DE FAED ===")
p104_1 = "".join(faed[i] for i in range(len(faed)) if is_prime(i + 1))
p104_0 = "".join(faed[i] for i in range(len(faed)) if is_prime(i))
print(f"len(p104 1-based)={len(p104_1)}, len(p104 0-based)={len(p104_0)}, len(abba1)={len(abba1)}")

for lbl, pstr in [("1-based (len 104)", p104_1), ("0-based (len 104)", p104_0)]:
    sub_a = [c for c, b in zip(pstr, abba1) if b == 'a']
    sub_b = [c for c, b in zip(pstr, abba1) if b == 'b']
    ca, cb = Counter(sub_a), Counter(sub_b)
    chi2 = 0.0
    N = len(pstr)
    for ch in alpha:
        tot = ca[ch] + cb[ch]
        if tot > 0:
            chi2 += (ca[ch] - tot * len(sub_a) / N) ** 2 / (tot * len(sub_a) / N)
            chi2 += (cb[ch] - tot * len(sub_b) / N) ** 2 / (tot * len(sub_b) / N)
    z = (chi2 - 8) / math.sqrt(16)
    print(f"  {lbl}: chi2(a vs b)={chi2:.2f} (df=8, z={z:+.2f})")
    print(f"    bit=0 ('a', n={len(sub_a)}): {''.join(sub_a)}")
    print(f"    bit=1 ('b', n={len(sub_b)}): {''.join(sub_b)}")

# 5. Check NON-CARRYING ADDITION / SUBTRACTION (VIC Step 2) between faed and dbbi / s0 / p32_vic / matrixsumlist
print("\n=== 4. TEST VIC STEP-2 (SUMA/RESTA SIN ACARREO MOD 9 Y MOD 10) SOBRE FAED ===")
p32_vic = "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112"
msl = "6108766549978798108108736759668"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
s0 = "".join(chr(ord('A') + ((ord(dbbi[i]) - ord('a')) - (ord(M91[i]) - ord('A'))) % 26) for i in range(91))

# Check if ANY keystream subtraction/addition on faed produces a HIGHER chi2 / stronger VIC escape signature or English IC!
def eval_stream(nums, label):
    c = Counter(nums)
    n = len(nums)
    base = max(nums) + 1
    m = 9 if base <= 9 else 10
    chi2 = sum((c[d] - n/m)**2 / (n/m) for d in range(m))
    top2 = c.most_common(3)
    if chi2 > 30:
        print(f"  [SIGNAL] {label:38s}: chi2={chi2:6.2f}, top3={top2}")

faed_08 = [ord(c) - ord('a') for c in faed]
faed_19 = [ord(c) - ord('a') + 1 for c in faed]
dbbi_08 = [ord(c) - ord('a') for c in dbbi]
dbbi_19 = [ord(c) - ord('a') + 1 for c in dbbi]
p32_d = [int(c) for c in p32_vic]
msl_d = [int(c) for c in msl]
abba_d = [0 if c == 'a' else 1 for c in abba1]

streams = [
    ("dbbi_08", dbbi_08),
    ("dbbi_19", dbbi_19),
    ("dbbi_08_rev", dbbi_08[::-1]),
    ("p32_vic", p32_d),
    ("msl", msl_d),
    ("abba1", abba_d),
]
for kname, ks in streams:
    for mod in (9, 10):
        src = faed_08 if mod == 9 else faed_19
        sub = [(src[i] - ks[i % len(ks)]) % mod for i in range(len(src))]
        add = [(src[i] + ks[i % len(ks)]) % mod for i in range(len(src))]
        eval_stream(sub, f"faed - {kname} (mod {mod})")
        eval_stream(add, f"faed + {kname} (mod {mod})")

# Also check Fibonacci / Chain-addition undo (s[i] - s[i-1]) on faed and dbbi!
print("\n=== 5. TEST CHAIN-ADDITION UNDO (DIFERENCIAS CONSECUTIVAS) EN DBBI Y FAED ===")
for name, arr in [("dbbi_08", dbbi_08), ("dbbi_19", dbbi_19), ("faed_08", faed_08), ("faed_19", faed_19)]:
    for lag in (1, 2, 3, 4, 5, 6, 7, 13, 14):
        for mod in (9, 10):
            diff = [(arr[i] - arr[i - lag]) % mod for i in range(lag, len(arr))]
            c = Counter(diff)
            n = len(diff)
            chi2 = sum((c[d] - n/mod)**2 / (n/mod) for d in range(mod))
            if chi2 > 28:
                print(f"  [SIGNAL] {name} lag={lag:2d} mod={mod}: chi2={chi2:6.2f}, top3={c.most_common(3)}")
