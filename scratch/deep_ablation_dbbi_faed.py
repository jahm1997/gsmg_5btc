import base64
import json
import math
import random
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

# 1. Print full text of key Telegram messages
print("=== FULL TELEGRAM HINTS ===")
with open(BASE / "hj_docs_CREATOR-LOG.md", encoding="utf-8", errors="ignore") as f:
    for line in f:
        for mid in ["| 3338 |", "| 3923 |", "| 8000 |", "| 32579 |", "| 66573 |", "| 66592 |"]:
            if mid in line:
                print(line.strip())

# 2. Check all 4 blobs
print("\n=== 4 BLOBS ===")
for fn in ["ct_p32_trailing.txt", "ct_salphaseion.txt", "ct_cosmic.txt", "ct_urlblob.txt"]:
    raw = (BASE / fn).read_text().strip()
    b = base64.b64decode("".join(raw.split()))
    print(f"{fn:22s}: b64={len(raw):4d}, raw={len(b):4d}, magic={b[:8]}, salt={b[8:16].hex()}, ct={len(b)-16:4d} (blocks={(len(b)-16)/16})")

# 3. Statistical & structural deep dive on dbbi, faed, agda, cfob
sopa = (BASE / "sopa_salphaseion_cruda.txt").read_text().strip()
with open(BASE / "bloques_salphaseion.json") as f:
    B = json.load(f)

dbbi = B["dbbi"]
faed = B["faed"]
abba1 = B["abba1"]
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

print("\n=== FRECUENCIAS Y ESTADÍSTICA REAL ===")
for name, s in [("dbbi", dbbi), ("faed", faed)]:
    c = Counter(s)
    n = len(s)
    ic = sum(v*(v-1) for v in c.values()) / (n*(n-1))
    chi2 = sum((c[ch] - n/9)**2 / (n/9) for ch in "abcdefghi")
    print(f"\n{name} (len={n}): IC={ic:.5f} (uniform 1/9={1/9:.5f}), chi2(df=8)={chi2:.2f}")
    for ch in "abcdefghi":
        z = (c[ch] - n/9) / math.sqrt(n*(1/9)*(8/9))
        print(f"  {ch} ({ord(ch)-ord('a')+1}): {c[ch]:3d} ({100*c[ch]/n:5.2f}%)  z={z:+.2f}")

# 4. Ablation control on (dbbi - M91) mod 26
s0 = "".join(chr(ord('A') + ((ord(dbbi[i]) - ord('a')) - (ord(M91[i]) - ord('A'))) % 26) for i in range(91))
print("\n=== ABLACION s0 = (dbbi - M91) mod 26 ===")
print("s0:", s0)
print("IC(s0):", sum(v*(v-1) for v in Counter(s0).values()) / (91*90), "(random=0.03846, English=0.0667)")
# Check if YOUWON could happen with shuffled dbbi or what is exact prob under dbbi's empirical distribution
c_dbbi = Counter(dbbi)
p_youwon_pos21 = 1.0
for idx, target in zip(range(21, 27), "YOUWON"):
    req_d = (ord(target) - ord('A') + ord(M91[idx]) - ord('A')) % 26
    ch = chr(ord('a') + req_d)
    p = c_dbbi[ch] / 91.0
    p_youwon_pos21 *= p
    print(f"  pos {idx}: M91={M91[idx]}, target={target} -> req dbbi='{ch}' (actual='{dbbi[idx]}'), emp_p={p:.3f}")
print(f"Prob exacta de YOUWON en pos 21 con distribución empírica de dbbi: {p_youwon_pos21:.2e} (1 en {1/p_youwon_pos21:,.0f})")

# Check ALL 26*26 shifts and Vigenere/Beaufort of (dbbi, M91)
# Wait: what about dbbi mapped as 1..9 instead of 0..8? That's just +1 shift (Caesar)!
print("\n=== CHEQUEO DE TODAS LAS RESTAS/SUMAS dbbi <-> M91 (mod 26) ===")
s0_plus = "".join(chr(ord('A') + ((ord(dbbi[i]) - ord('a')) + (ord(M91[i]) - ord('A'))) % 26) for i in range(91))
s0_rev = "".join(chr(ord('A') + ((ord(M91[i]) - ord('A')) - (ord(dbbi[i]) - ord('a'))) % 26) for i in range(91))
print("dbbi - M91:", s0)
print("dbbi + M91:", s0_plus)
print("M91 - dbbi:", s0_rev)

# 5. Check autocorrelation & Kasiski on dbbi and faed!
print("\n=== AUTOCORRELACIÓN (periodos 1..40) ===")
for name, s in [("dbbi", dbbi), ("faed", faed)]:
    n = len(s)
    best = []
    for lag in range(1, min(41, n//2)):
        matches = sum(1 for i in range(n - lag) if s[i] == s[i + lag])
        rate = matches / (n - lag)
        expected = sum((v/n)**2 for v in Counter(s).values())
        se = math.sqrt(expected*(1-expected)/(n-lag))
        z = (rate - expected) / se
        best.append((z, lag, rate, matches))
    best.sort(reverse=True)
    print(f"{name} top-5 lags:", [(lag, f"rate={r:.3f}", f"z={z:+.2f}") for z, lag, r, m in best[:5]])

# 6. Check n-gram repetitions in faed and dbbi
print("\n=== REPETICIONES DE SUBCADENAS >= 5 EN FAED Y DBBI ===")
for name, s, min_l in [("dbbi", dbbi, 4), ("faed", faed, 6)]:
    reps = {}
    for L in range(min_l, 15):
        seen = {}
        for i in range(len(s) - L + 1):
            sub = s[i:i+L]
            if sub in seen:
                reps.setdefault(sub, [seen[sub]]).append(i)
            else:
                seen[sub] = i
    print(f"{name} (len>={min_l}):")
    for sub, idxs in sorted(reps.items(), key=lambda x: (-len(x[0]), x[0]))[:15]:
        diffs = [idxs[j+1]-idxs[j] for j in range(len(idxs)-1)]
        print(f"  '{sub}' (len={len(sub)}) at {idxs}, diffs={diffs}")
