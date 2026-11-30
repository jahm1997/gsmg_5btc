import json
import math
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]
alpha = "abcdefghi"

def analyze_structure(name, s):
    print("=" * 80)
    print(f"ANALISIS ESTRUCTURAL PROFUNDO: {name} (len={len(s)})")
    print("=" * 80)
    
    # 1. Phase-dependent distributions (mod 2, mod 3, mod 4, mod 5, mod 6, mod 7)
    for mod in (2, 3, 4, 5, 6, 7):
        print(f"\n--- Frecuencia por posición mod {mod} ---")
        chi2_total = 0.0
        for r in range(mod):
            sub = s[r::mod]
            c = Counter(sub)
            n = len(sub)
            chi2 = sum((c[ch] - n/9)**2 / (n/9) for ch in alpha)
            chi2_total += chi2
            top3 = ", ".join(f"{k}:{v}" for k, v in c.most_common(4))
            print(f"  pos%{mod}=={r} (n={n:3d}, chi2={chi2:5.1f}): {top3}")
        # Compare homogeneity across phases (contingency table chi2)
        obs = [[Counter(s[r::mod])[ch] for ch in alpha] for r in range(mod)]
        row_sums = [sum(row) for row in obs]
        col_sums = [sum(obs[r][j] for r in range(mod)) for j in range(9)]
        N = len(s)
        hom_chi2 = 0.0
        for r in range(mod):
            for j in range(9):
                exp = row_sums[r] * col_sums[j] / N
                if exp > 0:
                    hom_chi2 += (obs[r][j] - exp)**2 / exp
        df = (mod - 1) * 8
        z_hom = (hom_chi2 - df) / math.sqrt(2 * df)
        print(f"  >> Test de homogeneidad entre fases mod {mod}: chi2={hom_chi2:.2f} (df={df}, z={z_hom:+.2f})")

    # 2. Bigram matrix (9x9)
    print(f"\n--- Matriz de bigramas (fila -> col) de {name} ---")
    bg = Counter(s[i:i+2] for i in range(len(s)-1))
    print("    " + " ".join(f"{c:>3s}" for c in alpha))
    for r in alpha:
        row = " ".join(f"{bg[r+c]:3d}" for c in alpha)
        print(f"  {r}: {row}")
    # Test independence of consecutive symbols (Markov chi2)
    N = len(s) - 1
    c1 = Counter(s[:-1])
    c2 = Counter(s[1:])
    m_chi2 = 0.0
    for a in alpha:
        for b in alpha:
            exp = c1[a] * c2[b] / N
            if exp > 0:
                m_chi2 += (bg[a+b] - exp)**2 / exp
    z_m = (m_chi2 - 64) / math.sqrt(128)
    print(f"  >> Test de independencia Markov orden-1: chi2={m_chi2:.2f} (df=64, z={z_m:+.2f})")
    
    # Top anomalous bigrams (high positive z-score vs independence)
    anoms = []
    for a in alpha:
        for b in alpha:
            exp = c1[a] * c2[b] / N
            if exp > 0:
                z = (bg[a+b] - exp) / math.sqrt(exp)
                anoms.append((z, a+b, bg[a+b], exp))
    anoms.sort(reverse=True)
    print("  Top bigramas MÁS frecuentes de lo esperado:", [(ab, cnt, f"exp={exp:.1f}", f"z={z:+.2f}") for z, ab, cnt, exp in anoms[:8]])
    print("  Top bigramas MENOS frecuentes de lo esperado:", [(ab, cnt, f"exp={exp:.1f}", f"z={z:+.2f}") for z, ab, cnt, exp in anoms[-8:]])

    # 3. Non-overlapping pairs (if even) and triplets (if %3==0)
    if len(s) % 2 == 0:
        pairs = Counter(s[i:i+2] for i in range(0, len(s), 2))
        print(f"\n  Pares no-solapados (n={len(s)//2}, únicos={len(pairs)}): top10={pairs.most_common(10)}")
    if len(s) % 3 == 0:
        trips = Counter(s[i:i+3] for i in range(0, len(s), 3))
        print(f"\n  Tríos no-solapados (n={len(s)//3}, únicos={len(trips)}): top10={trips.most_common(10)}")

analyze_structure("dbbi", dbbi)
analyze_structure("faed", faed)
