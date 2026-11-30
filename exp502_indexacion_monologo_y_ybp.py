#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 502 — Paso 7:
1. Indexacion cruzada de dbbi (saltos acumulados 0..8 y 1..9, 5 posiciones 'i',
   5 posiciones 'x' de s0, 24 primos) sobre architect_full_monologue.txt y M91.
2. Evaluacion combinada de candidatos_yellowblueprimes.json + cadenas emergentes
   contra ct_cosmic, ct_salphaseion y ct_p32_trailing en gsmg_oracle.py.
"""

import base64
import hashlib
import json
import os
from collections import Counter
import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    DBBI = json.load(f)["dbbi"]
with open(os.path.join(BASE_DIR, "architect_full_monologue.txt"), "r", encoding="utf-8") as f:
    MONO = f.read().strip()
with open(os.path.join(BASE_DIR, "candidatos_yellowblueprimes.json"), "r", encoding="utf-8") as f:
    YBP_LIST = [item["valor"] for item in json.load(f)]

M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
S0 = "".join(chr(((ord(DBBI[i]) - ord(M91[i])) % 26) + 97) for i in range(91))

def ic(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    c = Counter(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))

def is_prime(n: int) -> bool:
    if n < 2: return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0: return False
    return True

def main():
    print("=== EXP 502: PASO 7 — INDEXACION EN MONOLOGO + CANDIDATOS YBP ===")
    print(f"Longitud MONO: {len(MONO)}")

    # 1. Saltos acumulados de dbbi sobre MONO (desde inicio, desde final, y 1-based)
    extractions = {}
    for base_name, offset in [("a0_i8", 0), ("a1_i9", 1)]:
        vals = [ord(ch) - 97 + offset for ch in DBBI]
        # Acumulado desde 0
        acc = 0
        s_fwd = []
        s_rev = []
        for v in vals:
            acc += v
            s_fwd.append(MONO[acc % len(MONO)])
            s_rev.append(MONO[-(acc % len(MONO)) - 1])
        extractions[f"acc_fwd_{base_name}"] = "".join(s_fwd)
        extractions[f"acc_rev_{base_name}"] = "".join(s_rev)

        # Tambien indexando MONO con (i*17 + v) y saltos sobre M91
        acc_m91 = 0
        s_m91 = []
        for v in vals:
            acc_m91 = (acc_m91 + v) % 91
            s_m91.append(M91[acc_m91])
        extractions[f"acc_m91_{base_name}"] = "".join(s_m91)

    # Posiciones especificas: 5 'i' de dbbi, 5 'x' de s0, 24 primos <= 90
    i_pos = [i for i, ch in enumerate(DBBI) if ch == "i"]
    x_pos = [i for i, ch in enumerate(S0) if ch == "x"]
    p_pos = [i for i in range(91) if is_prime(i)]

    extractions["mono_at_dbbi_i"] = "".join(MONO[p] for p in i_pos)
    extractions["mono_at_s0_x"] = "".join(MONO[p] for p in x_pos)
    extractions["mono_at_primes24"] = "".join(MONO[p] for p in p_pos)
    extractions["m91_at_dbbi_i"] = "".join(M91[p] for p in i_pos)
    extractions["m91_at_s0_x"] = "".join(M91[p] for p in x_pos)
    extractions["m91_at_primes24"] = "".join(M91[p] for p in p_pos)

    for k, v in extractions.items():
        print(f"  [{k}] (len={len(v)}, IC={ic(v):.5f}): {v}")

    # 2. Combinatoria de YBP_LIST + cadenas emergentes en Mensaje Maestro y SalPhaseIon
    cands = list(extractions.values())
    ms_vals = ["matrixsumlist", "1812", "21", "rab", ".RABNARVODNHUBYAXVA.KDNXUORA.CNBOA"]
    lw_vals = ["lastwordsbeforearchichoice", "yourselfself", "goodluckneverthelessireallyhopeyouretheone", "ciaobellao", "enter", "thispassword", "lord"]
    yy_vals = ["yinyang", "8686", "86/86", "halfandbetterhalf", "youwondesk", "seedsquick", "btc", "estonia", "jqzxw"]

    for ybp in YBP_LIST:
        cands.append(ybp)
        for ms in ms_vals:
            for lw in lw_vals:
                for yy in yy_vals:
                    cands.append(f"{ybp}{ms}{lw}{yy}")
                    cands.append(f"{ybp} {ms} {lw} {yy}")

    cands = list(dict.fromkeys(cands))
    print(f"\nTotal candidatos unicos para oraculo: {len(cands)}")

    blobs = {}
    for bname, fname in [("salph", "ct_salphaseion.txt"), ("p32", "ct_p32_trailing.txt"), ("cosmic", "ct_cosmic.txt")]:
        with open(os.path.join(BASE_DIR, fname), "rb") as f:
            blobs[bname] = base64.b64decode(b"".join(f.read().split()))

    hits = 0
    total = 0
    for cand in cands:
        pws = [("raw", cand.encode()), ("sha256hex", hashlib.sha256(cand.encode()).hexdigest().encode())]
        # Si es candidato largo de 4 ingredientes, evaluarlo principalmente en cosmic (y en salph/p32 si es corto)
        target_blobs = ("cosmic",) if len(cand) > 35 and " " not in cand[:10] else ("salph", "p32", "cosmic")
        for bname in target_blobs:
            for md in ("sha256", "md5"):
                for ptype, pw in pws:
                    total += 1
                    res = gsmg_oracle.evaluar_candidato_aes(blobs[bname], pw, md=md)
                    if res is not None:
                        hits += 1
                        print(f"[HIT!] {bname} | md={md} | {ptype} | cand={cand[:50]} | {res['tipo']}")
    print(f"Evaluacion oracular completada: {total} pruebas -> {hits} hits.")

if __name__ == "__main__":
    main()
