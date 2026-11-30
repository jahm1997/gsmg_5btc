#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 599 (Salida 1): Mapeo 1-a-1 de dbbi (91 chars), dbbi[::-1] y S0 = (dbbi - M91) mod 26
sobre los 91 ceros del tablero Genesis 14x14 (81 #FFFFFF + 9 #FFF200 + 1 #FEFEFE).

Cumple protocolo strict-compliance:
1. Control Positivo real (gsmg_oracle sobre ct_phase2 y ct_phase32 + espiral CCW -> gsmg.io/theseedisplanted)
   y control positivo sintetico (Cesar / Vigenere / Beaufort).
2. Mapeo en todas las familias ortogonales (espiral CCW/CW in/out, filas, columnas, serpentinas).
3. Extraccion completa de 10 marcas (9Y + 1F), 9Y, 1F, 81 blancas (IC, frecuencias, 9x9, palabras BIP39),
   e indices 0..90 en dbbi (columnas C04, C06, C10 y letras b, e, c, i).
4. Evaluacion criptografica exhaustiva fuera de BigInt contra ct_salphaseion, ct_p32_trailing, ct_cosmic
   (KDF sha256 y md5 + secp256k1).
5. Ablacion y estadistica Monte Carlo (1,000 muestras aleatorias de 10 posiciones en dbbi): Z-score y p-valor.
"""

import base64
import hashlib
import json
import math
import os
import random
import sys
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)
import gsmg_oracle  # noqa: E402

M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
THESEED = "theseedisplanted"
GSMG_URL = "gsmg.io/theseedisplanted"
MSL = "matrixsumlist"
CENTER4 = {(6, 6), (7, 6), (7, 7), (6, 7)}
ANOM_COLS = {4, 6, 10}


def load_ct(filename: str) -> bytes:
    path = os.path.join(BASE_DIR, filename)
    with open(path, "rb") as f:
        raw = f.read().strip()
    if raw.startswith(b"Salted__"):
        return raw
    return base64.b64decode(b"".join(raw.split()))


def ic(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    c = Counter(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def caesar(s: str, shift: int) -> str:
    return "".join(chr(((ord(ch) - 97 + shift) % 26) + 97) for ch in s)


def vigenere(s: str, key: str) -> str:
    k = [ord(c) - 97 for c in key]
    kl = len(k)
    return "".join(chr(((ord(ch) - 97 - k[i % kl]) % 26) + 97) for i, ch in enumerate(s))


def beaufort(s: str, key: str) -> str:
    k = [ord(c) - 97 for c in key]
    kl = len(k)
    return "".join(chr(((k[i % kl] - (ord(ch) - 97)) % 26) + 97) for i, ch in enumerate(s))


def gen_spiral(N: int = 14, ccw: bool = True) -> list[tuple[int, int]]:
    grid = [[-1] * N for _ in range(N)]
    r, c = 0, 0
    dr, dc = (1, 0) if ccw else (0, 1)
    spiral = []
    for step in range(N * N):
        spiral.append((r, c))
        grid[r][c] = step
        nr, nc = r + dr, c + dc
        if not (0 <= nr < N and 0 <= nc < N and grid[nr][nc] == -1):
            if ccw:
                if (dr, dc) == (1, 0):
                    dr, dc = 0, 1
                elif (dr, dc) == (0, 1):
                    dr, dc = -1, 0
                elif (dr, dc) == (-1, 0):
                    dr, dc = 0, -1
                elif (dr, dc) == (0, -1):
                    dr, dc = 1, 0
            else:
                if (dr, dc) == (0, 1):
                    dr, dc = 1, 0
                elif (dr, dc) == (1, 0):
                    dr, dc = 0, -1
                elif (dr, dc) == (0, -1):
                    dr, dc = -1, 0
                elif (dr, dc) == (-1, 0):
                    dr, dc = 0, 1
            nr, nc = r + dr, c + dc
        r, c = nr, nc
    return spiral


def build_orderings(tab: list[str]) -> dict[str, list[tuple[int, int]]]:
    def is_zero_outer(rc):
        r, c = rc
        return rc not in CENTER4 and tab[r][c] in ("W", "Y", "F")

    sp_ccw = gen_spiral(14, ccw=True)
    sp_cw = gen_spiral(14, ccw=False)
    assert set(sp_ccw[192:]) == CENTER4, f"Centro inesperado: {sp_ccw[192:]}"
    assert set(sp_cw[192:]) == CENTER4, f"Centro CW inesperado: {sp_cw[192:]}"

    raw_orders = {
        "sp_ccw_in": sp_ccw[:192],
        "sp_ccw_out": list(reversed(sp_ccw[:192])),
        "sp_cw_in": sp_cw[:192],
        "sp_cw_out": list(reversed(sp_cw[:192])),
        "row_LR_TB": [(r, c) for r in range(14) for c in range(14)],
        "row_RL_TB": [(r, c) for r in range(14) for c in range(13, -1, -1)],
        "row_LR_BT": [(r, c) for r in range(13, -1, -1) for c in range(14)],
        "row_serp_LR": [(r, c) for r in range(14) for c in (range(14) if r % 2 == 0 else range(13, -1, -1))],
        "row_serp_RL": [(r, c) for r in range(14) for c in (range(13, -1, -1) if r % 2 == 0 else range(14))],
        "col_TB_LR": [(r, c) for c in range(14) for r in range(14)],
        "col_BT_LR": [(r, c) for c in range(14) for r in range(13, -1, -1)],
        "col_TB_RL": [(r, c) for c in range(13, -1, -1) for r in range(14)],
        "col_serp_TB": [(r, c) for c in range(14) for r in (range(14) if c % 2 == 0 else range(13, -1, -1))],
        "col_serp_BT": [(r, c) for c in range(14) for r in (range(13, -1, -1) if c % 2 == 0 else range(14))],
    }
    zero_orders = {}
    for name, coords in raw_orders.items():
        z = [rc for rc in coords if is_zero_outer(rc)]
        assert len(z) == 91, f"{name} dio {len(z)} ceros en lugar de 91"
        zero_orders[name] = z
    return zero_orders


def load_bip39() -> set[str]:
    path = os.path.join(BASE_DIR, "wordlist_bip39.txt")
    if not os.path.exists(path):
        return set()
    with open(path, "r", encoding="utf-8") as f:
        return {w.strip().lower() for w in f if len(w.strip()) >= 3}


def find_bip39_hits(s: str, words: set[str]) -> list[str]:
    if not words:
        return []
    hits = []
    for w in words:
        if len(w) >= 4 and w in s:
            hits.append(w)
    return sorted(set(hits))


def analyze_9x9(s81: str) -> tuple[list[float], list[float]]:
    rows = [s81[r * 9:(r + 1) * 9] for r in range(9)]
    cols = ["".join(s81[r * 9 + c] for r in range(9)) for c in range(9)]
    return [ic(r) for r in rows], [ic(c) for c in cols]


def main():
    print("=" * 80)
    print("EXP 599 (SALIDA 1) — MAPEO 1-A-1 SOBRE LOS 91 CEROS DEL TABLERO GENESIS 14x14")
    print("=" * 80)

    # Cargar datos canonicos
    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    DBBI = bloques["dbbi"]
    assert len(DBBI) == 91
    DBBI_REV = DBBI[::-1]
    S0 = "".join(chr(((ord(DBBI[i]) - ord(M91[i])) % 26) + 97) for i in range(91))

    with open(os.path.join(BASE_DIR, "tablero_genesis_14x14.json"), "r", encoding="utf-8") as f:
        tab = json.load(f)

    ct_p2 = load_ct("ct_phase2.txt")
    ct_p32 = load_ct("ct_phase32.txt")
    ct_salph = load_ct("ct_salphaseion.txt")
    ct_p32t = load_ct("ct_p32_trailing.txt")
    ct_cosmic = load_ct("ct_cosmic.txt")

    # 1. CONTROLES POSITIVOS
    print("\n[1] CONTROLES POSITIVOS OBLIGATORIOS")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        ct_p2, hashlib.sha256(b"causality").hexdigest().encode(), md="sha256"
    )
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        ct_p32,
        hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(),
        md="sha256",
    )
    print(f"  - ct_phase2.txt ('causality' sha256 hex): {res_p2['tipo'] if res_p2 else 'FAIL'} (racha={res_p2.get('racha') if res_p2 else 0})")
    print(f"  - ct_phase32.txt (sha256 hex): {res_p32['tipo'] if res_p32 else 'FAIL'} (racha={res_p32.get('racha') if res_p32 else 0})")
    assert res_p2 and res_p2["tipo"] == "ASCII_TEXT"
    assert res_p32 and res_p32["tipo"] == "ASCII_TEXT"

    sp_ccw = gen_spiral(14, ccw=True)
    bits_192 = "".join("1" if tab[r][c] in ("K", "B") else "0" for r, c in sp_ccw[:192])
    decoded_seed = bytes(int(bits_192[i:i + 8], 2) for i in range(0, 192, 8))
    print(f"  - Espiral CCW 192 bits -> {decoded_seed!r}")
    assert decoded_seed == b"gsmg.io/theseedisplanted"

    # Control positivo sintetico Cesar / Vigenere / Beaufort
    assert caesar("abc", 3) == "def"
    assert vigenere("theseedisplanted", "matrixsumlist") != "theseedisplanted"
    pt_vig = "theseedisplanted"
    ct_vig = "".join(chr(((ord(pt_vig[i]) - 97 + (ord(MSL[i % len(MSL)]) - 97)) % 26) + 97) for i in range(len(pt_vig)))
    assert vigenere(ct_vig, MSL) == pt_vig
    ct_beau = "".join(chr((((ord(MSL[i % len(MSL)]) - 97) - (ord(pt_vig[i]) - 97)) % 26) + 97) for i in range(len(pt_vig)))
    assert beaufort(ct_beau, MSL) == pt_vig
    print("  - Controles sinteticos Cesar / Vigenere / Beaufort: PASS")

    # Conteo tablero
    counts_tab = Counter("".join(tab))
    print(f"  - Tablero 14x14 conteos: {dict(counts_tab)} (Ceros exteriores = 81 W + 9 Y + 1 F = 91; 4 W centrales excluidas)")

    # 2. MAPEO 1-A-1 EN TODAS LAS FAMILIAS ORTOGONALES
    zero_orders = build_orderings(tab)
    bip39 = load_bip39()
    seqs = [("dbbi", DBBI), ("dbbi_rev", DBBI_REV), ("S0", S0)]

    print(f"\n[2] BASELINE SECUENCIAS COMPLETAS (N=91)")
    for sname, s in seqs:
        print(f"  - {sname:8s}: IC={ic(s):.6f}, freq={dict(sorted(Counter(s).items()))}")

    extracted_records = []
    print("\n[3] EXTRACCION COMPLETA POR ORDENAMIENTO (dbbi, dbbi_rev, S0)")
    for sname, seq in seqs:
        print("\n" + "-" * 80)
        print(f"SECUENCIA: {sname}")
        print("-" * 80)
        for oname, coords in zero_orders.items():
            marks_10 = []
            marks_9y = []
            mark_1f = ""
            mark_1f_idx = -1
            whites_81 = []
            idx_10 = []
            idx_9y = []
            for k, (r, c) in enumerate(coords):
                ch = seq[k]
                cell_type = tab[r][c]
                if cell_type in ("Y", "F"):
                    marks_10.append(ch)
                    idx_10.append(k)
                    if cell_type == "Y":
                        marks_9y.append(ch)
                        idx_9y.append(k)
                    else:
                        mark_1f = ch
                        mark_1f_idx = k
                else:
                    whites_81.append(ch)
            s10 = "".join(marks_10)
            s9 = "".join(marks_9y)
            s81 = "".join(whites_81)
            row_ics, col_ics = analyze_9x9(s81)
            anom_hits = [k for k in idx_10 if (k % 13) in ANOM_COLS]
            cols_hit = [k % 13 for k in idx_10]
            rows_hit = [k // 13 for k in idx_10]
            b_cnt = s10.count("b")
            e_cnt = s10.count("e")
            c_cnt = s10.count("c")
            i_cnt = s10.count("i")
            bip_10 = find_bip39_hits(s10, bip39)
            bip_9 = find_bip39_hits(s9, bip39)
            bip_81 = find_bip39_hits(s81, bip39)

            print(f"[{oname:12s}] 10M={s10} | 9Y={s9} | 1F={mark_1f}@{mark_1f_idx}")
            print(f"   81W = {s81}")
            print(f"   IC(81W)={ic(s81):.5f} | IC(10M)={ic(s10):.5f} | 9x9 max_rowIC={max(row_ics):.4f} max_colIC={max(col_ics):.4f}")
            print(f"   idx_10={idx_10} | cols={cols_hit} (C04/06/10 hits={len(anom_hits)}/10) | rows={rows_hit}")
            print(f"   letras_10M: b={b_cnt}, e={e_cnt}, c={c_cnt}, i={i_cnt} | BIP39(>=4): 10M={bip_10} 9Y={bip_9} 81W={bip_81[:5]}")

            extracted_records.append({
                "seq": sname,
                "order": oname,
                "s10": s10,
                "s9": s9,
                "s1f": mark_1f,
                "s81": s81,
                "idx_10": idx_10,
                "anom_hits": len(anom_hits),
                "b_cnt": b_cnt,
                "e_cnt": e_cnt,
                "ic_81": ic(s81),
                "ic_10": ic(s10),
            })

    # 4. ESTADISTICA Y ABLACION MONTE CARLO (1,000 muestras aleatorias de 10 posiciones en dbbi)
    print("\n" + "=" * 80)
    print("[4] ABLACION Y ESTADISTICA MONTE CARLO (N=1,000 permutaciones de 10 posiciones en dbbi)")
    print("=" * 80)
    rng = random.Random(599)
    mc_ic81, mc_ic10, mc_b, mc_e, mc_be, mc_anom = [], [], [], [], [], []
    all_idx = list(range(91))
    for _ in range(1000):
        samp = set(rng.sample(all_idx, 10))
        sub10 = "".join(DBBI[k] for k in range(91) if k in samp)
        sub81 = "".join(DBBI[k] for k in range(91) if k not in samp)
        mc_ic81.append(ic(sub81))
        mc_ic10.append(ic(sub10))
        mc_b.append(sub10.count("b"))
        mc_e.append(sub10.count("e"))
        mc_be.append(sub10.count("b") + sub10.count("e"))
        mc_anom.append(sum(1 for k in samp if (k % 13) in ANOM_COLS))

    def stats(arr):
        m = sum(arr) / len(arr)
        v = sum((x - m) ** 2 for x in arr) / len(arr)
        return m, math.sqrt(v) if v > 0 else 1e-9

    m_ic81, sd_ic81 = stats(mc_ic81)
    m_ic10, sd_ic10 = stats(mc_ic10)
    m_b, sd_b = stats(mc_b)
    m_e, sd_e = stats(mc_e)
    m_be, sd_be = stats(mc_be)
    m_anom, sd_anom = stats(mc_anom)

    print(f"  MC Baseline (1,000x): IC(81W)={m_ic81:.5f}+-{sd_ic81:.5f} | IC(10M)={m_ic10:.5f}+-{sd_ic10:.5f}")
    print(f"  MC Baseline (1,000x): b={m_b:.2f}+-{sd_b:.2f} | e={m_e:.2f}+-{sd_e:.2f} | b+e={m_be:.2f}+-{sd_be:.2f} | C04/06/10={m_anom:.2f}+-{sd_anom:.2f}")
    print("\n  Comparacion por ordenamiento sobre dbbi:")
    print(f"  {'Orden':13s} | {'IC(81W)':8s} {'Z':6s} | {'IC(10M)':8s} {'Z':6s} | {'b':2s} {'p(>=b)':7s} | {'e':2s} {'p(>=e)':7s} | {'C04/06/10':9s} {'p(>=hit)':8s}")
    for rec in extracted_records:
        if rec["seq"] != "dbbi":
            continue
        z81 = (rec["ic_81"] - m_ic81) / sd_ic81
        z10 = (rec["ic_10"] - m_ic10) / sd_ic10
        pb = sum(1 for x in mc_b if x >= rec["b_cnt"]) / 1000.0
        pe = sum(1 for x in mc_e if x >= rec["e_cnt"]) / 1000.0
        pa = sum(1 for x in mc_anom if x >= rec["anom_hits"]) / 1000.0
        print(
            f"  {rec['order']:13s} | {rec['ic_81']:.5f}  {z81:+5.2f} | {rec['ic_10']:.5f}  {z10:+5.2f} | "
            f"{rec['b_cnt']:2d} {pb:7.3f} | {rec['e_cnt']:2d} {pe:7.3f} | {rec['anom_hits']:2d}/10     {pa:7.3f}"
        )

    # 5. EVALUACION CRIPTOGRAFICA FUERA DE BIGINT
    print("\n" + "=" * 80)
    print("[5] EVALUACION CRIPTOGRAFICA EN gsmg_oracle (ct_salphaseion, ct_p32_trailing, ct_cosmic)")
    print("=" * 80)

    candidates: set[bytes] = set()

    def add_str_variants(s: str):
        if not s:
            return
        for base_s in (s, s[::-1], s.upper(), s[::-1].upper()):
            b = base_s.encode("utf-8")
            candidates.add(b)
            h_hex = hashlib.sha256(b).hexdigest().encode("utf-8")
            h_dig = hashlib.sha256(b).digest()
            candidates.add(h_hex)
            candidates.add(h_dig)

    hints_first = ["theseedisplanted", GSMG_URL, "479484", "ourfirsthintisyourlastcommand", "causality"]
    anstoo_list = ["ciaobellao", "causality", M91, MSL, "thispassword", "lastwordsbeforearchichoice"]
    hints_hex = [hashlib.sha256(h.encode()).hexdigest() for h in hints_first]
    anstoo_hex = [hashlib.sha256(a.encode()).hexdigest() for a in anstoo_list]

    vig_keys = [MSL, THESEED, M91]

    for rec in extracted_records:
        for base_piece in (rec["s10"], rec["s9"], rec["s81"]):
            # Cruda y sin b/e
            variants = [
                base_piece,
                base_piece.replace("b", ""),
                base_piece.replace("e", ""),
                base_piece.replace("b", "").replace("e", ""),
            ]
            # Cesar 1..25 sobre base_piece (y sin b/e para S0/dbbi)
            for sh in range(1, 26):
                variants.append(caesar(base_piece, sh))
            # Vigenere y Beaufort
            for vk in vig_keys:
                variants.append(vigenere(base_piece, vk))
                variants.append(beaufort(base_piece, vk))
            # Tambien usar s10 o s9 como clave sobre s81
            if len(base_piece) == 81:
                variants.append(vigenere(base_piece, rec["s10"]))
                variants.append(beaufort(base_piece, rec["s10"]))
                variants.append(vigenere(base_piece, rec["s9"]))
                variants.append(beaufort(base_piece, rec["s9"]))

            for v in variants:
                add_str_variants(v)

        # Combinaciones directas s81 + s10 y sandwich shabef
        add_str_variants(rec["s81"] + rec["s10"])
        add_str_variants(rec["s10"] + rec["s81"])
        for piece in (rec["s10"], rec["s9"], rec["s81"]):
            px_hex = hashlib.sha256(piece.encode()).hexdigest()
            for hh in hints_hex:
                candidates.add((hh + px_hex).encode())
                candidates.add((hh + "\n" + px_hex).encode())
            for ah in anstoo_hex:
                candidates.add((px_hex + ah).encode())
                candidates.add((px_hex + "\n" + ah).encode())
            # Sandwich completo: sha(hint) + sha(piece) + sha(anstoo)
            candidates.add((hints_hex[0] + px_hex + anstoo_hex[0]).encode())
            candidates.add((hints_hex[3] + px_hex + anstoo_hex[0]).encode())

    print(f"  Total passphrases unicas generadas: {len(candidates)}")

    # Chequeo SECP256K1 sobre digests de 32 bytes
    secp_hits = []
    for c in candidates:
        if len(c) == 32:
            ok, w = gsmg_oracle.check_secp256k1_privkey(c)
            if ok:
                secp_hits.append((c.hex(), w))
    print(f"  SECP256K1 hits directos (32B): {len(secp_hits)}")

    targets = [
        ("ct_salphaseion", ct_salph),
        ("ct_p32_trailing", ct_p32t),
        ("ct_cosmic", ct_cosmic),
    ]
    hits = []
    for cand in candidates:
        for md in ("sha256", "md5"):
            for tname, ct in targets:
                res = gsmg_oracle.evaluar_candidato_aes(ct, cand, md=md)
                if res is not None:
                    hits.append((tname, md, cand[:60], res))

    print(f"  AES oracle hits totales: {len(hits)}")
    for tname, md, cprev, res in hits[:20]:
        print(f"    HIT [{tname} | {md}] cand={cprev!r} -> {res}")


if __name__ == "__main__":
    main()
