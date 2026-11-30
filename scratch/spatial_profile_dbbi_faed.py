import json
import math
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]

def numeric_diagnostics(name, s):
    vals = [ord(c) - ord('a') + 1 for c in s]
    n = len(vals)
    mean = sum(vals) / n
    var = sum((x - mean)**2 for x in vals) / n
    print("=" * 80)
    print(f"RADIOGRAFÍA NUMÉRICA/ESPACIAL: {name} (len={n}, mean={mean:.3f}, std={math.sqrt(var):.3f})")
    print("=" * 80)
    
    # 1. Numeric Pearson autocorrelation for lags 1..30 (detects smooth signals / 2D images / runs!)
    ac_list = []
    for lag in range(1, min(40, n // 2)):
        num = sum((vals[i] - mean) * (vals[i+lag] - mean) for i in range(n - lag))
        r = num / ((n - lag) * var)
        z = r * math.sqrt(n - lag)
        ac_list.append((abs(z), z, lag, r))
    ac_list.sort(reverse=True)
    print("Top-10 autocorrelación numérica (Pearson r, |z|):")
    for az, z, lag, r in ac_list[:10]:
        print(f"  lag={lag:2d}: r={r:+.4f}, z={z:+.2f}")
    print(f"  lag= 1: r={sum((vals[i]-mean)*(vals[i+1]-mean) for i in range(n-1))/((n-1)*var):+.4f}")

    # 2. Run-length analysis (same symbol repeated k times)
    runs = []
    cur, cnt = s[0], 1
    for c in s[1:]:
        if c == cur:
            cnt += 1
        else:
            runs.append((cur, cnt))
            cur, cnt = c, 1
    runs.append((cur, cnt))
    long_runs = [(ch, k) for ch, k in runs if k >= 3]
    print(f"\nRachas >= 3 símbolos iguales ({len(long_runs)}): {long_runs}")

    # 3. Sliding window mean & dominant letters (window=30 for faed, 15 for dbbi)
    w = 30 if n > 200 else 15
    print(f"\nPerfil espacial (ventanas de {w}):")
    for start in range(0, n, w):
        seg = s[start:start+w]
        v = [ord(c)-ord('a')+1 for c in seg]
        c = Counter(seg)
        top = " ".join(f"{k}:{cnt}" for k, cnt in c.most_common(3))
        print(f"  [{start:3d}..{start+len(seg)-1:3d}] mean={sum(v)/len(v):.2f} | {top:18s} | {seg}")

    # 4. Check ASCII decimal segmentation (1..9 only -> 2-digit 32..99 or 3-digit 111..122, no '0'!)
    # Wait: what if some digits ARE ASCII 2-digit (65..99) and 3-digit (111..122)?
    # Check digit-pair distribution if treated as 2-digit numbers (sliding)
    # Specifically check how many pairs fall in [65..90] (A-Z) or [97..122] (a-z)!
    d19 = "".join(str(x) for x in vals)
    in_AZ = sum(1 for i in range(0, n-1, 2) if 65 <= int(d19[i:i+2]) <= 90)
    in_AZ_odd = sum(1 for i in range(1, n-1, 2) if 65 <= int(d19[i:i+2]) <= 90)
    print(f"\nPares 2-dígitos en rango ASCII A-Z (65..90): even={in_AZ}/{n//2} ({100*in_AZ/(n//2):.1f}%), odd={in_AZ_odd}/{(n-1)//2} ({100*in_AZ_odd/((n-1)//2):.1f}%)")

numeric_diagnostics("dbbi", dbbi)
numeric_diagnostics("faed", faed)
