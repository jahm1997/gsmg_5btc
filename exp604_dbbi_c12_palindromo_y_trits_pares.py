#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 604 — C12 (g,g,e,f,b,f,e) como operador de fila/palindromo sobre P0..P5
y Desfraccionamiento Base-3 (Trits 3^2=9 / Trifid 3^3=27) sobre dbbi (/strict-compliance).
"""

from __future__ import annotations

import base64
import hashlib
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
ALPHA27_SPACE_END = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
ALPHA27_SPACE_START = " ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHA27_UNDER = "abcdefghijklmnopqrstuvwxyz_"


def ic(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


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

    # Control sintetico Base-3 / Trifid 27
    sample = "THE QUICK BROWN FOX"
    trits = []
    for ch in sample:
        v = ALPHA27_SPACE_END.index(ch)
        trits.extend([v // 9, (v // 3) % 3, v % 3])
    rebuilt = "".join(ALPHA27_SPACE_END[trits[i] * 9 + trits[i + 1] * 3 + trits[i + 2]] for i in range(0, len(trits), 3))
    assert rebuilt == sample
    print("  [PASS] Control sintetico Base-3 / Trifid-27 round-trip OK")


def analyze_c12_and_trits(dbbi: str) -> None:
    print("\n=== [1] ABLACION DE C12 (g,g,e,f,b,f,e) Y CAPA t2=1 ({b,e,h}) ===")
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    c12 = "".join(r[12] for r in rows)
    assert c12 == "ggefbf e".replace(" ", "")

    # Probabilidad Monte Carlo del patron A A B C D C B en 7 letras extraidas de dbbi
    rng = random.Random(42)
    pool = list(dbbi)
    pat_hits = 0
    pal5_hits = 0
    n_mc = 20000
    for _ in range(n_mc):
        s = rng.sample(pool, 7)
        if s[2] == s[6] and s[3] == s[5]:
            pal5_hits += 1
            if s[0] == s[1]:
                pat_hits += 1
    print(f"  C12 = {c12!r} | Palindromo 5 (R2..R6): {pal5_hits}/{n_mc} (p={pal5_hits/n_mc:.5f}) | Con R0==R1: {pat_hits}/{n_mc} (p={pat_hits/n_mc:.5f})")

    # Distribucion Base-3: val = 0..8 -> t1 = val//3, t2 = val%3
    vals = [ALPHA9.index(ch) for ch in dbbi]
    t1 = [v // 3 for v in vals]
    t2 = [v % 3 for v in vals]
    print(f"  t1 ({'{abc,def,ghi}'}): {dict(sorted(Counter(t1).items()))}")
    print(f"  t2 ({'{adg,beh,cfi}'}): {dict(sorted(Counter(t2).items()))} -> t2=1 ({{b,e,h}}) = {t2.count(1)}/91 ({100*t2.count(1)/91:.2f}%)")

    # t2 en pares P0..P5: izquierda (pares) vs derecha (impares)
    left_t2 = Counter(ALPHA9.index(rows[r][c]) % 3 for r in range(7) for c in range(0, 12, 2))
    right_t2 = Counter(ALPHA9.index(rows[r][c]) % 3 for r in range(7) for c in range(1, 12, 2))
    print(f"  t2 en C00..C11: izq={dict(sorted(left_t2.items()))} | der={dict(sorted(right_t2.items()))}")


def trits_to_27(trits: list[int], alpha: str) -> str:
    return "".join(alpha[trits[i] * 9 + trits[i + 1] * 3 + trits[i + 2]] for i in range(0, len(trits) - 2, 3))


def build_candidates(dbbi: str) -> list[tuple[str, str]]:
    cands: list[tuple[str, str]] = []
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    pairs_7x6 = [[r[p * 2 : p * 2 + 2] for p in range(6)] for r in rows]
    c12 = [r[12] for r in rows]
    c12_v = [ALPHA9.index(ch) for ch in c12]

    # 1. Operador C12 sobre P0..P5
    # 1a) Desplazamiento modular (+/- C12[r] mod 9) por fila sobre P0..P5
    for sign in (1, -1):
        shifted_rows = []
        for r in range(7):
            sr = "".join(ALPHA9[(ALPHA9.index(ch) + sign * c12_v[r]) % 9] for ch in rows[r][:12])
            shifted_rows.append(sr)
        cands.append((f"c12_shift9_s{sign}_row", "".join(shifted_rows)))
        cands.append((f"c12_shift9_s{sign}_col", "".join(shifted_rows[r][c] for c in range(12) for r in range(7))))

    # 1b) Rotacion horizontal de los 6 pares P0..P5 por C12[r] % 6
    for direction in (1, -1):
        rot_pairs = []
        for r in range(7):
            k = (direction * c12_v[r]) % 6
            rp = pairs_7x6[r][k:] + pairs_7x6[r][:k]
            rot_pairs.append("".join(rp))
        cands.append((f"c12_rot6_d{direction}", "".join(rot_pairs)))

    # 1c) Plegado del palindromo R2..R6 alrededor de R4: (R2, R6) y (R3, R5)
    for op_name, fn in (
        ("add9", lambda a, b: (a + b) % 9),
        ("sub9", lambda a, b: (a - b) % 9),
        ("rsub9", lambda a, b: (b - a) % 9),
    ):
        fold_26 = "".join(ALPHA9[fn(ALPHA9.index(rows[2][c]), ALPHA9.index(rows[6][c]))] for c in range(12))
        fold_35 = "".join(ALPHA9[fn(ALPHA9.index(rows[3][c]), ALPHA9.index(rows[5][c]))] for c in range(12))
        cands.append((f"pal_fold_{op_name}_26_35", fold_26 + fold_35))
        cands.append((f"pal_fold_{op_name}_full", rows[0][:12] + rows[1][:12] + fold_26 + fold_35 + rows[4][:12]))

    # 2. Desfraccionamiento Base-3 (Trits y Trifid 3^3 = 27)
    for order_name, seq in (
        ("row91", dbbi),
        ("col91", "".join(rows[r][c] for c in range(13) for r in range(7))),
        ("p84_row", "".join(rows[r][:12] for r in range(7))),
        ("p84_col", "".join(rows[r][c] for c in range(12) for r in range(7))),
    ):
        vals = [ALPHA9.index(ch) for ch in seq]
        t1 = [v // 3 for v in vals]
        t2 = [v % 3 for v in vals]
        for aname, alpha in (("AZ_", ALPHA27_SPACE_END), ("_AZ", ALPHA27_SPACE_START), ("az_", ALPHA27_UNDER)):
            cands.append((f"trifid_{order_name}_t1_{aname}", trits_to_27(t1, alpha)))
            cands.append((f"trifid_{order_name}_t2_{aname}", trits_to_27(t2, alpha)))
            cands.append((f"trifid_{order_name}_t1t2_{aname}", trits_to_27(t1 + t2, alpha)))
            cands.append((f"trifid_{order_name}_t2t1_{aname}", trits_to_27(t2 + t1, alpha)))
            # Periodos Trifid clasicos (agrupando t1, t2 en bloques de periodo p)
            for p in (3, 6, 7, 9, 13):
                stream = []
                for i in range(0, len(vals), p):
                    stream.extend(t1[i : i + p])
                    stream.extend(t2[i : i + p])
                cands.append((f"trifid_p{p}_{order_name}_{aname}", trits_to_27(stream, alpha)))

    return [(t, s) for t, s in cands if s]


def eval_oracle(cands: list[tuple[str, str]]) -> None:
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
        for vtag, v in ((tag, txt), (f"{tag}_rev", txt[::-1]), (f"{tag}_lower", txt.lower())):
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


def main() -> None:
    run_positive_controls()
    raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    dbbi = raw_soup.split("z")[0][:91]
    analyze_c12_and_trits(dbbi)
    cands = build_candidates(dbbi)
    print(f"\n=== [2] MUESTRAS DE SALIDAS ({len(cands)} candidatos base) ===")
    for tag, txt in sorted(cands, key=lambda x: ic(x[1]), reverse=True)[:10]:
        print(f"  {tag:32s} | len={len(txt):2d} | IC={ic(txt):.4f} | {txt[:55]}")
    eval_oracle(cands)


if __name__ == "__main__":
    main()
