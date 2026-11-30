#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_dbbi_m91rev_null.py
Verificacion pareada exacta del maximo IC=0.05641 en dbbi <-> M91[::-1]
frente a 1.000 permutaciones de dbbi (preservando histograma) evaluando
LAS MISMAS 1.092 configuraciones (3 modos * 91 shifts * 4 ops) que el barrido real.
"""
import json, os, random, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
M91_REV = M91[::-1]
VIC_ALPHA = "FUBCDORA.LETHINGKYMVPS.JQZXW"[:27]
VIC_MAP = {ch: i for i, ch in enumerate(VIC_ALPHA)}

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]

def ic_int(seq):
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (91 * 90)

# Precomputar arrays de indices (0..25) y vic (0..26)
D_FWD = [ord(c) - 97 for c in DBBI]
D_REV = D_FWD[::-1]
M_FWD = [ord(c.lower()) - 97 for c in M91]
M_REV = [ord(c.lower()) - 97 for c in M91_REV]
DV_FWD = [VIC_MAP.get(c.upper(), 0) for c in DBBI]
DV_REV = DV_FWD[::-1]
MV_FWD = [VIC_MAP.get(c.upper(), 0) for c in M91]
MV_REV = [VIC_MAP.get(c.upper(), 0) for c in M91_REV]

def max_ic_matched(d_arr, dv_arr):
    d_rev = d_arr[::-1]
    dv_rev = dv_arr[::-1]
    best = 0.0
    pairs = [
        (d_arr, M_REV, dv_arr, MV_REV),
        (d_rev, M_FWD, dv_rev, MV_FWD),
        (d_rev, M_REV, dv_rev, MV_REV),
    ]
    for da, ma, dva, mva in pairs:
        for sh in range(91):
            mr = ma[sh:] + ma[:sh]
            mvr = mva[sh:] + mva[:sh]
            # mod 26 sub, bft, add, vic27 sub
            s_sub = [(da[i] - mr[i]) % 26 for i in range(91)]
            # bft tiene exactamente los mismos conteos de frecuencia que -s_sub mod 26 -> mismo IC!
            s_add = [(da[i] + mr[i]) % 26 for i in range(91)]
            s_vic = [(dva[i] - mvr[i]) % 27 for i in range(91)]
            for arr in (s_sub, s_add, s_vic):
                v = ic_int(arr)
                if v > best:
                    best = v
    return best

def worker_null(seeds):
    out = []
    for sd in seeds:
        rng = random.Random(sd)
        p = list(D_FWD)
        rng.shuffle(p)
        # mantener correspondencia exacta entre D_FWD y DV_FWD permutando indices 0..90
        idx = list(range(91))
        rng2 = random.Random(sd)
        rng2.shuffle(idx)
        da = [D_FWD[i] for i in idx]
        dva = [DV_FWD[i] for i in idx]
        out.append(max_ic_matched(da, dva))
    return out

if __name__ == "__main__":
    t0 = time.time()
    real_max = max_ic_matched(D_FWD, DV_FWD)
    # Imprimir la cadena exacta de sh=52 m26_sub dbbirev_vs_M91rev
    mr52 = M91_REV[52:] + M91_REV[:52]
    s52 = "".join(chr((ord(DBBI[::-1][i]) - ord(mr52[i])) % 26 + 97) for i in range(91))
    print(f"Observado max_IC (1.092 pruebas): {real_max:.5f}")
    print(f"Cadena sh=52 completa (91 chars): {s52}")
    print(f"Hist sh=52: {Counter(s52)}")

    seeds = list(range(10000, 11000))
    chunks = [seeds[i:i+100] for i in range(0, 1000, 100)]
    nulls = []
    with ProcessPoolExecutor(max_workers=10) as ex:
        for res in ex.map(worker_null, chunks):
            nulls.extend(res)
    mu = sum(nulls) / len(nulls)
    sd = (sum((x - mu) ** 2 for x in nulls) / len(nulls)) ** 0.5
    z = (real_max - mu) / sd
    p_corr = sum(1 for x in nulls if x >= real_max) / len(nulls)
    print(f"Nulo PAREADO (1.000 perms x 1.092 pruebas): mu={mu:.5f} sd={sd:.5f} | z={z:+.2f} | p_corregido={p_corr:.4f}")
    print(f"Tiempo: {time.time() - t0:.2f}s")
