#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 601 — Alineacion Interna P0: dbbi (13x7 = 91) vs abba1 (7-bit ASCII = 13x7 = 91)
y Desacoplamiento por Letras Repetidas de "matrixsumlist" (/strict-compliance).

Reutiliza:
  - gsmg_oracle.py (evaluar_candidato_aes, check_secp256k1_privkey, racha_imprimible)
  - bloques_salphaseion.json ("dbbi", "abba1")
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

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
MSL_TEXT = "matrixsumlist"
MSL_ROWS = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
MSL_COLS = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
ALPHA9 = "abcdefghi"
ALPHA26 = "abcdefghijklmnopqrstuvwxyz"


def ic(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    c = Counter(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    n = len(s)
    return -sum((v / n) * math.log2(v / n) for v in Counter(s).values())


def load_targets() -> dict[str, bytes]:
    targets = {}
    for name in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"):
        raw = (BASE_DIR / name).read_bytes()
        targets[name] = base64.b64decode(b"".join(raw.split()))
    return targets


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


def decode_abba1(abba1: str) -> tuple[str, list[str], list[str]]:
    assert len(abba1) == 104, f"len(abba1)={len(abba1)}"
    bits_str = abba1.replace("a", "0").replace("b", "1")
    bytes_8 = [bits_str[i * 8 : (i + 1) * 8] for i in range(13)]
    decoded = "".join(chr(int(b, 2)) for b in bytes_8)
    assert decoded == MSL_TEXT, f"Decoded {decoded!r} != {MSL_TEXT!r}"
    msbs = [b[0] for b in bytes_8]
    assert all(m == "0" for m in msbs), f"MSBs no constantes: {msbs}"
    bytes_7 = [b[1:] for b in bytes_8]  # 13 x 7 = 91 bits exactos
    print(f"  [PASS] abba1 (104b) -> 8-bit ASCII = {decoded!r}; MSB todos '0' -> 7-bit ASCII = 13x7 = 91 bits")
    return decoded, bytes_8, bytes_7


def shift_str(s: str, shifts: list[int], alpha: str, sign: int = 1) -> str:
    m = len(alpha)
    idx_map = {ch: i for i, ch in enumerate(alpha)}
    out = []
    for i, ch in enumerate(s):
        if ch in idx_map:
            out.append(alpha[(idx_map[ch] + sign * shifts[i % len(shifts)]) % m])
        else:
            out.append(ch)
    return "".join(out)


def build_alignment_candidates(dbbi: str, s0: str, bytes_8: list[str], bytes_7: list[str]) -> list[tuple[str, str]]:
    """Genera candidatos por alineacion 13x7 (dbbi vs abba1 7-bit) y desacoplamiento matrixsumlist."""
    cands: list[tuple[str, str]] = []
    # Matriz 7 filas x 13 cols de dbbi y s0
    d_rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    d_cols = ["".join(d_rows[r][c] for r in range(7)) for c in range(13)]
    s_rows = [s0[r * 13 : (r + 1) * 13] for r in range(7)]
    s_cols = ["".join(s_rows[r][c] for r in range(7)) for c in range(13)]

    # 1. Mascaras 7-bit (MSB->LSB y LSB->MSB) sobre 13x7
    for bname, b7_list in (("7b_msb", bytes_7), ("7b_lsb", [b[::-1] for b in bytes_7])):
        for src_name, cols in (("dbbi", d_cols), ("s0", s_cols)):
            # Por columnas (c=0..12, r=0..6) y por filas (r=0..6, c=0..12)
            for order_name, pairs in (
                ("col_major", [(c, r) for c in range(13) for r in range(7)]),
                ("row_major", [(c, r) for r in range(7) for c in range(13)]),
            ):
                keep1 = "".join(cols[c][r] for c, r in pairs if b7_list[c][r] == "1")
                keep0 = "".join(cols[c][r] for c, r in pairs if b7_list[c][r] == "0")
                zero1 = "".join("0" if b7_list[c][r] == "1" else cols[c][r] for c, r in pairs)
                zero0 = "".join("0" if b7_list[c][r] == "0" else cols[c][r] for c, r in pairs)
                cands.append((f"mask_{bname}_{src_name}_{order_name}_keep1", keep1))
                cands.append((f"mask_{bname}_{src_name}_{order_name}_keep0", keep0))
                cands.append((f"mask_{bname}_{src_name}_{order_name}_zero1", zero1))
                cands.append((f"mask_{bname}_{src_name}_{order_name}_zero0", zero0))

                # Desplazamiento por bit (0/1) y XOR con valor de bit
                bit_shifts = [int(b7_list[c][r]) for c, r in pairs]
                flat = "".join(cols[c][r] for c, r in pairs)
                alpha = ALPHA9 if src_name == "dbbi" else ALPHA26
                cands.append((f"bitshift_p1_{bname}_{src_name}_{order_name}", shift_str(flat, bit_shifts, alpha, 1)))
                cands.append((f"bitshift_m1_{bname}_{src_name}_{order_name}", shift_str(flat, bit_shifts, alpha, -1)))

    # 2. Vigenere / Beaufort con "matrixsumlist" (periodo 13) y orden ASCII/alfabetico
    msl_a0 = [ord(ch) - 97 for ch in MSL_TEXT]
    msl_ord = [ord(ch) for ch in MSL_TEXT]
    msl_pop = [b.count("1") for b in bytes_7]
    for src_name, text, alpha in (("dbbi", dbbi, ALPHA9), ("dbbi26", dbbi, ALPHA26), ("s0", s0, ALPHA26)):
        for kname, shifts in (("msl_a0", msl_a0), ("msl_ord", msl_ord), ("msl_pop", msl_pop)):
            cands.append((f"vig_{src_name}_{kname}_pos", shift_str(text, shifts, alpha, 1)))
            cands.append((f"vig_{src_name}_{kname}_neg", shift_str(text, shifts, alpha, -1)))

    # 3. Desacoplamiento por letras repetidas de "matrixsumlist"
    # m={0,8}, t={2,12}, i={4,10}, s={6,11}, singles={1,3,5,7,9}
    groups = {
        "grp_m": [0, 8],
        "grp_t": [2, 12],
        "grp_i": [4, 10],
        "grp_s": [6, 11],
        "grp_mi": [0, 4, 8, 10],
        "grp_is": [4, 6, 10, 11],
        "grp_mis": [0, 4, 6, 8, 10, 11],
        "grp_rep8": [0, 2, 4, 6, 8, 10, 11, 12],
        "grp_singles5": [1, 3, 5, 7, 9],
        "grp_top5_b": [0, 4, 6, 10, 11],
        "grp_no_c04_c06": [0, 1, 2, 3, 5, 7, 8, 9, 10, 11, 12],
        "grp_no_c04_c06_c10": [0, 1, 2, 3, 5, 7, 8, 9, 11, 12],
    }
    for gname, cols_idx in groups.items():
        cands.append((f"{gname}_col", "".join(d_cols[c] for c in cols_idx)))
        cands.append((f"{gname}_row", "".join(d_rows[r][c] for r in range(7) for c in cols_idx)))

    # Parejas repetidas: diferencia y suma mod 9 / mod 26 entre columnas gemelas
    for pname, (c1, c2) in (("pair_m", (0, 8)), ("pair_t", (2, 12)), ("pair_i", (4, 10)), ("pair_s", (6, 11))):
        v1 = [ALPHA9.index(ch) for ch in d_cols[c1]]
        v2 = [ALPHA9.index(ch) for ch in d_cols[c2]]
        cands.append((f"{pname}_add9", "".join(ALPHA9[(a + b) % 9] for a, b in zip(v1, v2))))
        cands.append((f"{pname}_sub9", "".join(ALPHA9[(a - b) % 9] for a, b in zip(v1, v2))))

    # 4. Parejas de sumas (MSL_ROWS[c], MSL_COLS[c]) sobre las 13 columnas de dbbi
    row_shifts13 = MSL_ROWS[:13]
    col_shifts13 = MSL_COLS[:13]
    sum_shifts13 = [r + c for r, c in zip(row_shifts13, col_shifts13)]
    diff_shifts13 = [r - c for r, c in zip(row_shifts13, col_shifts13)]
    xor_shifts13 = [r ^ c for r, c in zip(row_shifts13, col_shifts13)]
    for sname, sh in (
        ("mslR13", row_shifts13),
        ("mslC13", col_shifts13),
        ("mslSum13", sum_shifts13),
        ("mslDiff13", diff_shifts13),
        ("mslXor13", xor_shifts13),
    ):
        for sign in (1, -1):
            cands.append((f"{sname}_dbbi9_{sign}", shift_str(dbbi, sh, ALPHA9, sign)))
            cands.append((f"{sname}_dbbi26_{sign}", shift_str(dbbi, sh, ALPHA26, sign)))
            cands.append((f"{sname}_s0_26_{sign}", shift_str(s0, sh, ALPHA26, sign)))

    return cands


def run_ablation_stats(dbbi: str, bytes_7: list[str], n_perm: int = 1000) -> None:
    print("\n=== [4] ABLACION ESTADISTICA (1,000 PERMUTACIONES DE COLUMNAS) ===")
    d_cols = ["".join(dbbi[r * 13 + c] for r in range(7)) for c in range(13)]
    b_counts = [col.count("b") for col in d_cols]
    pop_7 = [b.count("1") for b in bytes_7]
    is_mis = [1 if ch in ("m", "i", "s") else 0 for ch in MSL_TEXT]
    is_rep = [1 if MSL_TEXT.count(ch) > 1 else 0 for ch in MSL_TEXT]

    def corr(xs: list[float], ys: list[float]) -> float:
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
        return num / den if den > 0 else 0.0

    obs_r_pop = corr(b_counts, pop_7)
    obs_mis_b = sum(b for b, m in zip(b_counts, is_mis) if m)
    obs_rep_b = sum(b for b, rp in zip(b_counts, is_rep) if rp)

    # Overlap celda-a-celda entre 'b' en dbbi y '1' en abba1_7bit
    obs_b_on_1 = sum(1 for c in range(13) for r in range(7) if d_cols[c][r] == "b" and bytes_7[c][r] == "1")
    obs_e_on_1 = sum(1 for c in range(13) for r in range(7) if d_cols[c][r] == "e" and bytes_7[c][r] == "1")
    keep1_obs = "".join(d_cols[c][r] for c in range(13) for r in range(7) if bytes_7[c][r] == "1")
    keep0_obs = "".join(d_cols[c][r] for c in range(13) for r in range(7) if bytes_7[c][r] == "0")
    ic1_obs, ic0_obs = ic(keep1_obs), ic(keep0_obs)

    rng = random.Random(42)
    null_r_pop, null_mis_b, null_b1, null_ic1, null_ic0 = [], [], [], [], []
    idxs = list(range(13))
    for _ in range(n_perm):
        perm = idxs[:]
        rng.shuffle(perm)
        p_pop = [pop_7[i] for i in perm]
        p_mis = [is_mis[i] for i in perm]
        p_b7 = [bytes_7[i] for i in perm]
        null_r_pop.append(corr(b_counts, p_pop))
        null_mis_b.append(sum(b for b, m in zip(b_counts, p_mis) if m))
        null_b1.append(sum(1 for c in range(13) for r in range(7) if d_cols[c][r] == "b" and p_b7[c][r] == "1"))
        k1 = "".join(d_cols[c][r] for c in range(13) for r in range(7) if p_b7[c][r] == "1")
        k0 = "".join(d_cols[c][r] for c in range(13) for r in range(7) if p_b7[c][r] == "0")
        null_ic1.append(ic(k1))
        null_ic0.append(ic(k0))

    def stats(arr: list[float], obs: float) -> tuple[float, float, float, float]:
        mu = sum(arr) / len(arr)
        sd = math.sqrt(sum((x - mu) ** 2 for x in arr) / len(arr))
        z = (obs - mu) / sd if sd > 0 else 0.0
        p = sum(1 for x in arr if x >= obs) / len(arr)
        return mu, sd, z, p

    mu, sd, z, p = stats(null_r_pop, obs_r_pop)
    print(f"  1) Corr(b_count, popcount_7bit): obs={obs_r_pop:+.4f} | null={mu:+.4f}±{sd:.4f} | Z={z:+.2f}, p_ge={p:.4f}")
    mu, sd, z, p = stats(null_mis_b, obs_mis_b)
    print(f"  2) 'b' en letras {{m,i,s}} (5 cols): obs={obs_mis_b}/25 | null={mu:.2f}±{sd:.2f} | Z={z:+.2f}, p_ge={p:.4f}")
    print(f"     ('b' en todas las repetidas {{m,t,i,s}} 8 cols: {obs_rep_b}/25)")
    mu, sd, z, p = stats(null_b1, obs_b_on_1)
    print(f"  3) Overlap 'b' en bit=1 (abba1_7b): obs={obs_b_on_1}/25 ('e'={obs_e_on_1}/18) | null={mu:.2f}±{sd:.2f} | Z={z:+.2f}, p_ge={p:.4f}")
    mu1, sd1, z1, p1 = stats(null_ic1, ic1_obs)
    mu0, sd0, z0, p0 = stats(null_ic0, ic0_obs)
    print(f"  4) IC(keep_bit1, len={len(keep1_obs)}): obs={ic1_obs:.5f} | null={mu1:.5f}±{sd1:.5f} | Z={z1:+.2f}, p_ge={p1:.4f}")
    print(f"     IC(keep_bit0, len={len(keep0_obs)}): obs={ic0_obs:.5f} | null={mu0:.5f}±{sd0:.5f} | Z={z0:+.2f}, p_ge={p0:.4f}")


def expand_passphrases(base_cands: list[tuple[str, str]]) -> dict[bytes, str]:
    """Expande a passphrases unicas (directo, sha256hex, sha256raw, \\n, sandwich shabef)."""
    unique: dict[bytes, str] = {}
    shabef_prefixes = [
        ("hint", hashlib.sha256(b"ourfirsthintisyourlastcommand").hexdigest()),
        ("anstoo", hashlib.sha256(b"anstoo").hexdigest()),
        ("ciao", hashlib.sha256(b"ciaobellao").hexdigest()),
    ]
    seen_texts = set()
    for tag, txt in base_cands:
        if not txt or txt in seen_texts:
            continue
        seen_texts.add(txt)
        for vtag, v in ((tag, txt), (f"{tag}_rev", txt[::-1]), (f"{tag}_UP", txt.upper())):
            b = v.encode("utf-8")
            unique.setdefault(b, f"{vtag}|raw")
            unique.setdefault(b + b"\n", f"{vtag}|raw_nl")
            h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
            h_raw = hashlib.sha256(b).digest()
            unique.setdefault(h_hex, f"{vtag}|sha256hex")
            unique.setdefault(h_raw, f"{vtag}|sha256raw")
            for ptag, phex in shabef_prefixes:
                h_str = h_hex.decode("ascii")
                unique.setdefault((phex + h_str).encode("ascii"), f"{vtag}|shabef_{ptag}_L")
                unique.setdefault((h_str + phex).encode("ascii"), f"{vtag}|shabef_{ptag}_R")
    return unique


def eval_oracle(unique_pws: dict[bytes, str], targets: dict[str, bytes]) -> None:
    print(f"\n=== [3] EVALUACION EN ORACULO AES ({len(unique_pws)} passphrases unicas x 3 targets x 2 KDFs) ===")
    t0 = time.time()
    hits = []
    for tname, ct_raw in targets.items():
        for md in ("sha256", "md5"):
            pkcs7_cnt = 0
            max_racha = 0
            best_tag = ""
            salt = ct_raw[8:16]
            ct_enc = ct_raw[16:]
            for pw, tag in unique_pws.items():
                key, iv = gsmg_oracle.openssl_kdf(pw, salt, md=md)
                pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, key, iv)
                pt_unpad = gsmg_oracle.unpad_pkcs7(pt_nopad)
                if pt_unpad is not None:
                    pkcs7_cnt += 1
                r = gsmg_oracle.racha_imprimible(pt_unpad if pt_unpad else pt_nopad)
                if r > max_racha:
                    max_racha = r
                    best_tag = tag
                if r >= 24:
                    res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                    if res:
                        hits.append((tname, md, tag, res))
                if pt_unpad and len(pt_unpad) >= 32:
                    for off in range(len(pt_unpad) - 31):
                        ok, w = gsmg_oracle.check_secp256k1_privkey(pt_unpad[off : off + 32])
                        if ok:
                            hits.append((tname, md, tag, f"SECP256K1_{w}"))
            exp_pkcs7 = len(unique_pws) / 255.0
            print(f"  {tname:20s} | {md:6s} | pkcs7={pkcs7_cnt:3d} (exp={exp_pkcs7:.1f}) | max_racha={max_racha:2d} ({best_tag})")
    print(f"  Tiempo oracle: {time.time() - t0:.2f}s | Hits duros: {len(hits)}")
    for h in hits:
        print(f"  [HIT!] {h}")


def main() -> None:
    run_positive_controls()
    data = json.loads((BASE_DIR / "bloques_salphaseion.json").read_text(encoding="utf-8"))
    dbbi = data["dbbi"]
    abba1 = data["abba1"]
    s0 = "".join(chr(((ord(dbbi[i]) - ord(M91[i])) % 26) + 97) for i in range(91))

    print("\n=== [1] ALINEACION MATRIXSUMLIST (13) vs COLUMNAS DBBI (13x7) ===")
    _, bytes_8, bytes_7 = decode_abba1(abba1)
    d_cols = ["".join(dbbi[r * 13 + c] for r in range(7)) for c in range(13)]
    print("  Idx  MSL  7bit_bin  pop  b_cnt  dbbi_col  R_sum  C_sum")
    for c in range(13):
        bc = d_cols[c].count("b")
        print(f"  C{c:02d}   {MSL_TEXT[c]}   {bytes_7[c]}   {bytes_7[c].count('1')}     {bc}     {d_cols[c]}    {MSL_ROWS[c]:2d}     {MSL_COLS[c]:2d}")

    cands = build_alignment_candidates(dbbi, s0, bytes_8, bytes_7)
    print(f"\n=== [2] SUBCONJUNTOS DESTACADOS ({len(cands)} candidatos base) ===")
    for tag, txt in cands:
        if any(k in tag for k in ("keep1", "keep0", "grp_m_", "grp_i_", "grp_s_", "grp_mis", "grp_singles5", "pair_")):
            if "s0" not in tag and "7b_lsb" not in tag:
                print(f"  {tag:36s} | len={len(txt):2d} | IC={ic(txt):.4f} | {txt[:60]}")

    targets = load_targets()
    unique_pws = expand_passphrases(cands)
    eval_oracle(unique_pws, targets)
    run_ablation_stats(dbbi, bytes_7, n_perm=1000)


if __name__ == "__main__":
    main()
