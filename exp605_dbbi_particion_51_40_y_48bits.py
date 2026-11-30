#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 605 — Particion 51+40 (t2==1 vs t2!=1) y flujo de 48 caracteres sin 'b' ni 'e'
en dbbi (91 chars), con ablacion del patron 'z'/~'z' y evaluacion en gsmg_oracle.py
(/strict-compliance).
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
ALPHA27_AZ_ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
ALPHA27__AZ = " ABCDEFGHIJKLMNOPQRSTUVWXYZ"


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


def bits_to_bytes(bits: str, invert_alt: int = 0) -> bytes:
    """invert_alt: 0=ninguno, 1=invertir bytes impares (1,3,...), 2=invertir bytes pares (0,2,...), 3=todos."""
    out = []
    for b_idx in range(len(bits) // 8):
        byte_val = int(bits[b_idx * 8 : (b_idx + 1) * 8], 2)
        if (
            (invert_alt == 1 and b_idx % 2 == 1)
            or (invert_alt == 2 and b_idx % 2 == 0)
            or (invert_alt == 3)
        ):
            byte_val ^= 0xFF
        out.append(byte_val)
    return bytes(out)


def analyze_partitions(dbbi: str) -> list[tuple[str, str]]:
    cands: list[tuple[str, str]] = []
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    orders = {
        "row": dbbi,
        "col": "".join(rows[r][c] for c in range(13) for r in range(7)),
        "serp": "".join(rows[r] if r % 2 == 0 else rows[r][::-1] for r in range(7)),
    }

    print("\n=== [1] PARTICION 51 (t2==1: {b,e,h}) + 40 (t2!=1: {a,d,g} vs {c,f,i}) ===")
    for oname, seq in orders.items():
        s51 = [ch for ch in seq if ALPHA9.index(ch) % 3 == 1]  # b,e,h -> 51
        s40 = [ch for ch in seq if ALPHA9.index(ch) % 3 != 1]  # 40
        s17 = [ch for ch in seq if ALPHA9.index(ch) % 3 == 0]  # a,d,g -> 17
        s23 = [ch for ch in seq if ALPHA9.index(ch) % 3 == 2]  # c,f,i -> 23
        assert len(s51) == 51 and len(s40) == 40 and len(s17) == 17 and len(s23) == 23

        # 40 bits: {a,d,g}->0, {c,f,i}->1 (y complementario)
        b40_01 = "".join("0" if ALPHA9.index(ch) % 3 == 0 else "1" for ch in s40)
        b40_10 = "".join("1" if ALPHA9.index(ch) % 3 == 0 else "0" for ch in s40)
        for bname, bits in (("01", b40_01), ("10", b40_10)):
            for inv in (0, 1, 2, 3):
                bs = bits_to_bytes(bits, invert_alt=inv)
                if oname == "row" and bname == "01" and inv in (0, 1):
                    print(f"  s40 ({oname}, map={bname}, inv={inv}): {bs!r} | hex={bs.hex()}")
                if all(32 <= b <= 126 for b in bs):
                    cands.append((f"s40_{oname}_{bname}_inv{inv}_ascii", bs.decode("ascii")))
                cands.append((f"s40_{oname}_{bname}_inv{inv}_hex", bs.hex()))

        # 51 trits ({b,e,h} -> 0,1,2) -> 17 tripletes (contiguos e intercalados 17x3)
        t51 = [ALPHA9.index(ch) // 3 for ch in s51]
        t51_cont = [t51[i * 3] * 9 + t51[i * 3 + 1] * 3 + t51[i * 3 + 2] for i in range(17)]
        t51_inter = [t51[i] * 9 + t51[i + 17] * 3 + t51[i + 34] for i in range(17)]
        for tname, vals17 in (("cont", t51_cont), ("inter", t51_inter)):
            for aname, alpha in (("AZ_", ALPHA27_AZ_), ("_AZ", ALPHA27__AZ)):
                txt17 = "".join(alpha[v] for v in vals17)
                cands.append((f"s51_{oname}_{tname}_{aname}", txt17))
                # Cruce 17 <-> 17 con s17 ({a,d,g})
                v17 = [ALPHA9.index(ch) // 3 for ch in s17]
                cands.append((f"s51x17_{oname}_{tname}_{aname}_add", "".join(alpha[(a + b) % 27] for a, b in zip(vals17, v17))))
                cands.append((f"s51x17_{oname}_{tname}_{aname}_sub", "".join(alpha[(a - b) % 27] for a, b in zip(vals17, v17))))
        if oname == "row":
            print(f"  s51 cont (AZ_): {''.join(ALPHA27_AZ_[v] for v in t51_cont)!r} | inter: {''.join(ALPHA27_AZ_[v] for v in t51_inter)!r}")

    print("\n=== [2] FLUJO DE 48 CARACTERES SIN 'b' NI 'e' (6 x 8 bits) ===")
    for oname, seq in orders.items():
        s48 = [ch for ch in seq if ch not in ("b", "e")]
        assert len(s48) == 48
        # Paridad 1-indexed (a=1,c=3,g=7,i=9 impares vs d=4,f=6,h=8 pares) y ASCII parity
        b48_odd1 = "".join("1" if (ALPHA9.index(ch) + 1) % 2 == 1 else "0" for ch in s48)
        b48_even1 = "".join("0" if (ALPHA9.index(ch) + 1) % 2 == 1 else "1" for ch in s48)
        for bname, bits in (("odd1", b48_odd1), ("even1", b48_even1)):
            for inv in (0, 1, 2, 3):
                bs = bits_to_bytes(bits, invert_alt=inv)
                if oname == "row" and bname == "odd1" and inv in (0, 1):
                    print(f"  s48 ({oname}, {bname}, inv={inv}): {bs!r} | hex={bs.hex()}")
                if all(32 <= b <= 126 for b in bs):
                    cands.append((f"s48_{oname}_{bname}_inv{inv}_ascii", bs.decode("ascii")))
                cands.append((f"s48_{oname}_{bname}_inv{inv}_hex", bs.hex()))
        cands.append((f"s48_{oname}_raw", "".join(s48)))

    return cands


def ablation_s40_bytes(dbbi: str, n_mc: int = 10000) -> None:
    print("\n=== [3] ABLACION ESTADISTICA DEL PATRON 'z' / ~'z' / 'w' / ~'Z' EN s40 ===")
    s40_obs = [ch for ch in dbbi if ALPHA9.index(ch) % 3 != 1]
    bits_obs = "".join("0" if ALPHA9.index(ch) % 3 == 0 else "1" for ch in s40_obs)
    bs_obs = bits_to_bytes(bits_obs, invert_alt=1)  # invirtiendo impares: b'zw...'
    ascii_cnt_obs = sum(1 for b in bs_obs if 32 <= b <= 126)

    rng = random.Random(42)
    chars = list(s40_obs)
    ge_ascii = 0
    z_first = 0
    for _ in range(n_mc):
        rng.shuffle(chars)
        bits = "".join("0" if ALPHA9.index(ch) % 3 == 0 else "1" for ch in chars)
        bs = bits_to_bytes(bits, invert_alt=1)
        if bs[0] == ord("z"):
            z_first += 1
        if sum(1 for b in bs if 32 <= b <= 126) >= ascii_cnt_obs:
            ge_ascii += 1
    print(f"  s40 (inv_impares): {bs_obs!r} -> {ascii_cnt_obs}/5 bytes imprimibles (p_ge={ge_ascii/n_mc:.4f}); Byte0=='z' en MC: {z_first}/{n_mc} (p={z_first/n_mc:.4f})")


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
        if not txt or txt in seen:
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

    print(f"\n=== [4] EVALUACION EN ORACULO AES ({len(unique)} passphrases unicas x 3 targets x 2 KDFs) ===")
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
    cands = analyze_partitions(dbbi)
    ablation_s40_bytes(dbbi, n_mc=10000)
    eval_oracle(cands)


if __name__ == "__main__":
    main()
