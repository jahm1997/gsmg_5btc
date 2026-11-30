#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 501 — Paso 6:
Cruce del Mensaje Maestro 2023 (ct_cosmic) y estructura dual de SalPhaseIon (ct_salphaseion)
incorporando las cadenas emergentes de nuestros experimentos + convencion de MAYUSCULAS sin punto
(Exp 451: GSMGIO...) y variantes shabef (SHA256 antes por bloque).
Evaluado estrictamente en gsmg_oracle.py.
"""

import base64
import hashlib
import os
import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def sha_hex(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()

def main():
    print("=== EXP 501: PASO 6 — MENSAJE MAESTRO + SALPH DUAL + CONVENCION MAYUSCULAS ===")

    # 1. Candidatos SalPhaseIon: [A] + sep + [B] y shabef
    slot_a = [
        "thispassword", "ourfirsthintisyourlastcommand", "causality",
        "theseedisplanted", "lord", "matrixsumlist",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    ]
    slot_b = [
        "youwondesk", "vicyouwondesk", "youwonguytoquitfeaddeskseedsquick",
        "seedsquick", "fead", "desk", "btc", "estonia", "rab", ".rab",
        "jqzxw", "..jqzxw", "yourselfself", "bhgfceebabbbbgaebhhffcci",
        "gmgitheilnd", "1812", "21", "8686", "halfandbetterhalf",
        "causality", "thematrixhasyou",
    ]
    salph_cands = []
    for a in slot_a:
        for b in slot_b:
            for case_fn in (lambda x: x, str.upper):
                aa = a if a.startswith("GSMGIO") else case_fn(a)
                bb = case_fn(b)
                sep = "ENTER" if case_fn is str.upper else "enter"
                salph_cands.extend([
                    aa + sep + bb,
                    aa + bb,
                    aa + " " + bb,
                    sha_hex(aa) + sep + bb,
                    aa + sep + sha_hex(bb),
                    sha_hex(aa) + sep + sha_hex(bb),
                ])

    # 2. Candidatos Mensaje Maestro (Cosmic): 4 ranuras en orden del autor
    r1_yb = ["yellowblueprimes", "bhgfceebabbbbgaebhhffcci", "gebcgcbbiehf", "gmgitheilnd"]
    r2_ms = ["matrixsumlist", "1812", "21", "rab", ".RABNARVODNHUBYAXVA.KDNXUORA.CNBOA"]
    r3_lw = ["lastwordsbeforearchichoice", "yourselfself", "enter", "thispassword", "lord"]
    r4_yy = ["yinyang", "8686", "86/86", "halfandbetterhalf", "youwondesk", "seedsquick", "btc", "estonia", "jqzxw"]

    cosmic_cands = []
    for y in r1_yb:
        for m in r2_ms:
            for l in r3_lw:
                for yy in r4_yy:
                    # Coherencia de casing (lower / UPPER) + shabef por bloque
                    for fn in (str.lower, str.upper):
                        y1, m1, l1, yy1 = fn(y), fn(m), fn(l), fn(yy)
                        cosmic_cands.append(y1 + m1 + l1 + yy1)
                        cosmic_cands.append(f"{y1} {m1} {l1} {yy1}")
                    cosmic_cands.append(sha_hex(y) + sha_hex(m) + sha_hex(l) + sha_hex(yy))

    salph_cands = list(dict.fromkeys(salph_cands))
    cosmic_cands = list(dict.fromkeys(cosmic_cands))
    print(f"Candidatos unicos -> SalPhaseIon: {len(salph_cands)} | Cosmic: {len(cosmic_cands)}")

    blobs = {}
    for bname, fname in [("salph", "ct_salphaseion.txt"), ("p32", "ct_p32_trailing.txt"), ("cosmic", "ct_cosmic.txt")]:
        with open(os.path.join(BASE_DIR, fname), "rb") as f:
            blobs[bname] = base64.b64decode(b"".join(f.read().split()))

    hits = 0
    total = 0

    # Evaluar salph_cands contra salph y p32
    for cand in salph_cands:
        for ptype, pw in [("raw", cand.encode()), ("sha256hex", sha_hex(cand).encode())]:
            for bname in ("salph", "p32"):
                for md in ("sha256", "md5"):
                    total += 1
                    res = gsmg_oracle.evaluar_candidato_aes(blobs[bname], pw, md=md)
                    if res is not None:
                        hits += 1
                        print(f"[HIT!] {bname} | md={md} | {ptype} | cand={cand[:60]} | {res['tipo']}")

    # Evaluar cosmic_cands contra cosmic (sha256 y md5)
    for cand in cosmic_cands:
        for ptype, pw in [("raw", cand.encode()), ("sha256hex", sha_hex(cand).encode())]:
            for md in ("sha256", "md5"):
                total += 1
                res = gsmg_oracle.evaluar_candidato_aes(blobs["cosmic"], pw, md=md)
                if res is not None:
                    hits += 1
                    print(f"[HIT!] cosmic | md={md} | {ptype} | cand={cand[:60]} | {res['tipo']}")

    print(f"Evaluacion oracular completada: {total} pruebas -> {hits} hits.")

if __name__ == "__main__":
    main()
