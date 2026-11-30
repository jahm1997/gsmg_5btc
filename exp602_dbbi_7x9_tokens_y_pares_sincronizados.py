#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 602 — Tokenizacion sincronizada 7x9 de dbbi (sin cruce C12->C00),
plantilla fija de pares P0..P5 || C12, cruce 63<->63 con AGDA,
y tabla Polibio 9x9 acoplada a "matrixsumlist" y C12 (/strict-compliance).
"""

from __future__ import annotations

import base64
import hashlib
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

ALPHA9 = "abcdefghi"
MSL_TEXT = "matrixsumlist"
MSL_28 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9, 8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
ENG_FREQ = "etaoinshrdlcumwfgypbvkjxqz0123456789"


def ic(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def load_data() -> tuple[str, str, str]:
    raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, agda, _cfob, _p3, _p4 = raw_soup.split("z")
    dbbi = p0[:91]
    abba1 = p0[91:195]
    assert len(dbbi) == 91 and len(agda) == 63 and len(abba1) == 104
    return dbbi, agda, abba1


def tokenize_row(row: str, escapes: set[str] = {"b", "e"}) -> list[str]:
    tokens = []
    i = 0
    while i < len(row):
        if row[i] in escapes and i + 1 < len(row):
            tokens.append(row[i : i + 2])
            i += 2
        else:
            tokens.append(row[i])
            i += 1
    return tokens


def run_positive_controls() -> None:
    print("=== [0] CONTROLES POSITIVOS OBLIGATORIOS ===")
    for fname, pw in (
        ("ct_phase2.txt", "causality"),
        ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = hashlib.sha256(pw.encode()).hexdigest().encode()
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT", f"Fallo control {fname}: {res}"
        print(f"  [PASS] {fname}: tipo={res['tipo']}, racha={res['racha']}")


def build_polybius_tables() -> dict[str, list[str]]:
    """Tablas 9x9 sobre alfabeto 'a'..'i' (81 celdas)."""
    base_chars = "abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ .,:-_/!?@#$%&*()[]"
    assert len(base_chars) == 81
    m91_dedup = "".join(dict.fromkeys("incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalf" + base_chars))[:81]
    seed_dedup = "".join(dict.fromkeys("theseedisplanted" + base_chars))[:81]
    msl_dedup = "".join(dict.fromkeys("matrixsumlist" + base_chars))[:81]
    return {
        "std81": [base_chars[r * 9 : (r + 1) * 9] for r in range(9)],
        "m91_81": [m91_dedup[r * 9 : (r + 1) * 9] for r in range(9)],
        "seed_81": [seed_dedup[r * 9 : (r + 1) * 9] for r in range(9)],
        "msl_81": [msl_dedup[r * 9 : (r + 1) * 9] for r in range(9)],
    }


def decode_pairs_polybius(pairs: list[str], table: list[str], swap: bool = False) -> str:
    out = []
    for p in pairs:
        if len(p) == 2 and p[0] in ALPHA9 and p[1] in ALPHA9:
            r, c = ALPHA9.index(p[0]), ALPHA9.index(p[1])
            if swap:
                r, c = c, r
            out.append(table[r][c])
    return "".join(out)


def mutual_info(xs: list[str], ys: list[str]) -> float:
    n = len(xs)
    cx, cy = Counter(xs), Counter(ys)
    cxy = Counter(zip(xs, ys))
    mi = 0.0
    for (x, y), v in cxy.items():
        mi += (v / n) * math.log2((v * n) / (cx[x] * cy[y]))
    return mi


def analyze_axis1_7x9(dbbi: str, agda: str) -> tuple[list[list[str]], list[str]]:
    print("\n=== [1] EJE 1: TOKENIZACION SINCRONIZADA 7x9 (SIN CRUCE C12->C00) ===")
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    tok_rows = [tokenize_row(r) for r in rows]
    tok_cont = tokenize_row(dbbi)
    print(f"  Tokens continuos (con cruce C12->C00): {len(tok_cont)} | Tokens por fila: {[len(r) for r in tok_rows]} (total={sum(len(r) for r in tok_rows)})")

    for r_idx, tr in enumerate(tok_rows):
        singles = sum(1 for t in tr if len(t) == 1)
        doubles = sum(1 for t in tr if len(t) == 2)
        print(f"  Fila {r_idx} (s={singles}, d={doubles}): {' '.join(f'{t:2s}' for t in tr)}")

    flat_row = [t for tr in tok_rows for t in tr]
    if len(flat_row) == 63:
        mi_obs = mutual_info(flat_row, list(agda))
        rng = random.Random(42)
        agda_list = list(agda)
        null_mi = []
        for _ in range(1000):
            rng.shuffle(agda_list)
            null_mi.append(mutual_info(flat_row, agda_list))
        mu = sum(null_mi) / len(null_mi)
        sd = math.sqrt(sum((x - mu) ** 2 for x in null_mi) / len(null_mi))
        z = (mi_obs - mu) / sd if sd > 0 else 0.0
        p = sum(1 for x in null_mi if x >= mi_obs) / len(null_mi)
        print(f"  Cruce 63 tokens vs AGDA (63): tipos_unicos={len(set(flat_row))}, MI={mi_obs:.4f} bits | null={mu:.4f}±{sd:.4f} | Z={z:+.2f}, p={p:.4f}")
    else:
        print(f"  [HALLAZGO] Al impedir el cruce C12->C00, el conteo de tokens cambia de 63 a {len(flat_row)}!")
        print(f"             Causa: Fila 2 termina en 'e' (C12) y Fila 4 termina en 'b' (C12), que en modo continuo absorbian C00 de la fila siguiente.")

    return tok_rows, flat_row


def analyze_axis2_pairs_and_slots(dbbi: str) -> tuple[list[list[str]], list[str], list[str]]:
    print("\n=== [2] EJE 2: TABLA DE 6 PARES (P0..P5) + C12 Y RANURAS FIJAS ===")
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    pairs_7x6 = [[r[p * 2 : p * 2 + 2] for p in range(6)] for r in rows]
    c12_col = [r[12] for r in rows]

    print("  Fila | P0(0,1) P1(2,3) P2(4,5) P3(6,7) P4(8,9) P5(10,11) || C12")
    for idx, (pr, c12) in enumerate(zip(pairs_7x6, c12_col)):
        print(f"   R{idx}  |  {'      '.join(pr)}      ||  {c12}")

    # Conteo de pares de Fila 0 repetidos en Filas 1..6 en fronteras pares
    r0_set = set(pairs_7x6[0])
    later_pairs = [p for row in pairs_7x6[1:] for p in row]
    obs_r0_hits = sum(1 for p in later_pairs if p in r0_set)

    # Gemelos (aa..ii) en pares alineados vs desfasados (impares)
    twins_even = sum(1 for r in rows for p in range(6) if r[2 * p] == r[2 * p + 1])
    twins_odd = sum(1 for r in rows for p in range(5) if r[2 * p + 1] == r[2 * p + 2])
    print(f"  Pares de Fila 0 ({sorted(r0_set)}) repetidos en R1..R6: {obs_r0_hits}/36")
    print(f"  Gemelos en fronteras pares P0..P5: {twins_even} | Gemelos cabalgando fronteras impares: {twins_odd}")

    # Ablacion Monte Carlo sobre los 42 pares (1000 permutaciones de los 91 chars por fila)
    rng = random.Random(42)
    null_hits, null_even, null_odd = [], [], []
    chars = list(dbbi)
    for _ in range(1000):
        rng.shuffle(chars)
        s = "".join(chars)
        r_sh = [s[r * 13 : (r + 1) * 13] for r in range(7)]
        r0_sh = set(r_sh[0][p * 2 : p * 2 + 2] for p in range(6))
        later_sh = [r_sh[r][p * 2 : p * 2 + 2] for r in range(1, 7) for p in range(6)]
        null_hits.append(sum(1 for p in later_sh if p in r0_sh))
        null_even.append(sum(1 for rw in r_sh for p in range(6) if rw[2 * p] == rw[2 * p + 1]))
        null_odd.append(sum(1 for rw in r_sh for p in range(5) if rw[2 * p + 1] == rw[2 * p + 2]))

    for label, obs, arr in (
        ("Repeticion pares R0 en R1..R6", obs_r0_hits, null_hits),
        ("Gemelos en pares P0..P5", twins_even, null_even),
        ("Gemelos en impares (cabalgando)", twins_odd, null_odd),
    ):
        mu = sum(arr) / len(arr)
        sd = math.sqrt(sum((x - mu) ** 2 for x in arr) / len(arr))
        z = (obs - mu) / sd if sd > 0 else 0.0
        print(f"  MC {label:32s}: obs={obs:2d} | null={mu:.2f}±{sd:.2f} | Z={z:+.2f}")

    return pairs_7x6, c12_col, later_pairs


def build_candidates(dbbi: str, agda: str, tok_rows: list[list[str]], flat_row: list[str], pairs_7x6: list[list[str]], c12_col: list[str]) -> list[tuple[str, str]]:
    cands: list[tuple[str, str]] = []
    flat_pairs = [p for row in pairs_7x6 for p in row]  # 42 pares
    flat_pairs_col = [pairs_7x6[r][c] for c in range(6) for r in range(7)]
    c12_str = "".join(c12_col)  # ggefbfe

    # 1. Polibio 9x9 sobre los 42 pares (fila, col y swap) + acoplado con C12 y matrixsumlist
    tables = build_polybius_tables()
    for tname, tbl in tables.items():
        for oname, plist in (("row", flat_pairs), ("col", flat_pairs_col)):
            for sw in (False, True):
                dec = decode_pairs_polybius(plist, tbl, swap=sw)
                cands.append((f"poly_{tname}_{oname}_sw{int(sw)}", dec))
                cands.append((f"poly_{tname}_{oname}_sw{int(sw)}+c12", dec + c12_str))

    # 2. Mapeo frecuencia sobre tokens sincronizados (row-major y col-major)
    freq_order = [t for t, _ in Counter(flat_row).most_common()]
    sub_map = {t: ENG_FREQ[i % len(ENG_FREQ)] for i, t in enumerate(freq_order)}
    cands.append(("tok_freq_row", "".join(sub_map[t] for t in flat_row)))
    cands.append(("tok_only_doubles", "".join(t for t in flat_row if len(t) == 2)))
    cands.append(("tok_only_singles", "".join(t for t in flat_row if len(t) == 1)))

    # 3. Plantilla fija: P2+P3+P5 (21 pares = 42 chars) y C08+C09+C12 (21 chars) y P0+P1+P4 (21 pares)
    p235 = "".join(pairs_7x6[r][c] for r in range(7) for c in (2, 3, 5))
    p014 = "".join(pairs_7x6[r][c] for r in range(7) for c in (0, 1, 4))
    c8912 = "".join(dbbi[r * 13 + c] for r in range(7) for c in (8, 9, 12))
    cands.extend([
        ("slot_P235_row", p235),
        ("slot_P014_row", p014),
        ("slot_C8912_row", c8912),
        ("slot_C12", c12_str),
        ("slot_P235_2nd", p235[1::2]),
        ("slot_P014_2nd", p014[1::2]),
    ])

    # 4. Cruce 42 pares con C12 (7) como clave ciclica de fila o desplazamiento mod 9
    c12_idx = [ALPHA9.index(ch) for ch in c12_str]
    shifted_pairs = []
    for r in range(7):
        for c in range(6):
            p = pairs_7x6[r][c]
            a, b = ALPHA9.index(p[0]), ALPHA9.index(p[1])
            shifted_pairs.append(ALPHA9[(a + c12_idx[r]) % 9] + ALPHA9[(b + c12_idx[r]) % 9])
    for tname, tbl in tables.items():
        cands.append((f"poly_c12shift_{tname}", decode_pairs_polybius(shifted_pairs, tbl)))

    # 5. Cruce con AGDA si len == 63 o tokens continuos (63)
    tok_cont = tokenize_row(dbbi)
    if len(tok_cont) == 63:
        pairs_tok_agda = Counter(zip(tok_cont, agda))
        # Seleccion por primera aparicion o paridad
        cands.append(("agda_x_tokcont_2nd", "".join(t[1] if len(t) == 2 else t for t, a in zip(tok_cont, agda) if int(a, 16) % 2 == 1) if all(ch in "0123456789abcdef" for ch in agda) else ""))

    return [(t, s) for t, s in cands if s]


def expand_and_eval(cands: list[tuple[str, str]]) -> None:
    targets = {
        name: base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))
        for name in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")
    }
    shabefs = [
        ("hint", hashlib.sha256(b"ourfirsthintisyourlastcommand").hexdigest()),
        ("anstoo", hashlib.sha256(b"anstoo").hexdigest()),
        ("ciao", hashlib.sha256(b"ciaobellao").hexdigest()),
    ]
    unique: dict[bytes, str] = {}
    seen = set()
    for tag, txt in cands:
        if txt in seen:
            continue
        seen.add(txt)
        for vtag, v in ((tag, txt), (f"{tag}_rev", txt[::-1]), (f"{tag}_UP", txt.upper())):
            b = v.encode("utf-8")
            unique.setdefault(b, f"{vtag}|raw")
            unique.setdefault(b + b"\n", f"{vtag}|raw_nl")
            hh = hashlib.sha256(b).hexdigest()
            unique.setdefault(hh.encode("ascii"), f"{vtag}|sha256hex")
            unique.setdefault(hashlib.sha256(b).digest(), f"{vtag}|sha256raw")
            for ptag, phex in shabefs:
                unique.setdefault((phex + hh).encode("ascii"), f"{vtag}|shabef_{ptag}_L")
                unique.setdefault((hh + phex).encode("ascii"), f"{vtag}|shabef_{ptag}_R")

    print(f"\n=== [3] EVALUACION EN ORACULO AES ({len(unique)} passphrases unicas x 3 targets x 2 KDFs) ===")
    t0 = time.time()
    hits = []
    for tname, ct_raw in targets.items():
        salt, ct_enc = ct_raw[8:16], ct_raw[16:]
        for md in ("sha256", "md5"):
            pkcs7_cnt = 0
            max_r = 0
            best_tag = ""
            for pw, tag in unique.items():
                key, iv = gsmg_oracle.openssl_kdf(pw, salt, md=md)
                pt_np = gsmg_oracle.decrypt_aes_cbc(ct_enc, key, iv)
                pt_up = gsmg_oracle.unpad_pkcs7(pt_np)
                if pt_up is not None:
                    pkcs7_cnt += 1
                r = gsmg_oracle.racha_imprimible(pt_up if pt_up else pt_np)
                if r > max_r:
                    max_r = r
                    best_tag = tag
                if r >= 24:
                    res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                    if res:
                        hits.append((tname, md, tag, res))
                if pt_up and len(pt_up) >= 32:
                    for off in range(len(pt_up) - 31):
                        ok, w = gsmg_oracle.check_secp256k1_privkey(pt_up[off : off + 32])
                        if ok:
                            hits.append((tname, md, tag, f"SECP256K1_{w}"))
            print(f"  {tname:20s} | {md:6s} | pkcs7={pkcs7_cnt:3d} (exp={len(unique)/255.0:.1f}) | max_racha={max_r:2d} ({best_tag})")
    print(f"  Tiempo oracle: {time.time() - t0:.2f}s | Hits duros: {len(hits)}")
    for h in hits:
        print(f"  [HIT!] {h}")


def main() -> None:
    run_positive_controls()
    dbbi, agda, _abba1 = load_data()
    tok_rows, flat_row = analyze_axis1_7x9(dbbi, agda)
    pairs_7x6, c12_col, _ = analyze_axis2_pairs_and_slots(dbbi)
    cands = build_candidates(dbbi, agda, tok_rows, flat_row, pairs_7x6, c12_col)
    print(f"\n  Total candidatos base generados: {len(cands)}")
    for t, s in cands[:12]:
        print(f"    {t:28s} | len={len(s):2d} | IC={ic(s):.4f} | {s[:55]}")
    expand_and_eval(cands)


if __name__ == "__main__":
    main()
