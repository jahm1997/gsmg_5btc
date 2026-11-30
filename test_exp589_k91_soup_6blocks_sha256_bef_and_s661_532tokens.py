"""
EXP 589: Sintesis de 3er Orden (EXP 588A + EXP 588B) — K91_soup (6 Bloques = 91 Chars),
         Traduccion Bidireccional `0..9 <-> o,a..i` (`shabef` = `sha256`),
         Grillas `S661` 2-esc(b,e)=532 (25 unicos Polybius) y 4-esc=429 (33x13),
         y Acoplamiento `faed` (570) <-> 6*K91_soup / H576_d2l.

  [0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance)
  [1] K91_soup (6 bloques decodificados de la sopa = 91 chars == len(dbbi)):
      - Matriz 7x13 lado a lado con dbbi, mascaras (C04,C06,C10, eichia, clean70, 25 'b')
      - Acoplamientos mod 26, ASCII +/-/^ y todas las 6! = 720 permutaciones vs MC nulo
  [2] Regla `shabef` = `sha256` (b=2,e=5,f=6) y traduccion `0..9 <-> o,a..i` antes/despues de SHA-256
  [3] Grillas 532 tokens (Polybius 5x5) & 429 (33x13), y `faed` vs 6*K91_soup / H576 (`0..9->o,a..i`)
  [4] Oraculo Criptografico (`gsmg_oracle.py`) + SECP256K1 (~3,500-4,500 passphrases unicas).
"""

from __future__ import annotations

import hashlib
import itertools
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402
from test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling import VIC149  # noqa: E402
from test_exp588a_s661_continuous_dbbi_faed_without_abba1 import (  # noqa: E402
    ALPHA_9,
    TRANS_08,
    TRANS_19,
    TeeLogger,
    ascii_metrics,
    check_secp_windows,
    decode_abba,
    decode_bigint_decimal,
    extract_clean70,
    index_of_coincidence,
    load_ct,
    load_quadgrams,
    periodic_mean_ic,
    score_qg,
    tokenize_escapes,
)
from test_exp588b_shabef_shabefanstoo_command_chain import (  # noqa: E402
    M52,
    M91,
    MSL_COL_DEC,
    MSL_DEC,
    MSL_ROW_DEC,
    PHASE0_HASH,
    PHASE0_TEXT,
    PHASE1_ANS,
    PHASE1_HASH,
    PHASE2_ANS,
    PHASE31_ANS,
    PHASE31_HASH,
    PHASE32_ANS,
    PHASE32_HASH,
    load_soup,
    sha_hex,
    sha_raw,
)

D2L = str.maketrans("0123456789", "oabcdefghi")
L2D = str.maketrans("oabcdefghi", "0123456789")

BLOCKS_SOUP = [
    "matrixsumlist",                  # 13 (abba1)
    "lastwordsbeforearchichoice",     # 26 (AGDA)
    "thispassword",                   # 12 (CFOB)
    "shabef",                         #  6 (P3[:6])
    "ourfirsthintisyourlastcommand",  # 29 (P3[6:35])
    "enter",                          #  5 (abba2)
]
BLOCKS_SHA256 = BLOCKS_SOUP[:3] + ["sha256"] + BLOCKS_SOUP[4:]
K91_SOUP = "".join(BLOCKS_SOUP)
K91_SHA256 = "".join(BLOCKS_SHA256)
K91_ANSTOO = "matrixsumlistlastwordsbeforearchichoicethispasswordourfirsthintisyourlastcommandenteranstoo"

COMMON_WORDS = (
    "THE", "AND", "FOR", "ARE", "BUT", "NOT", "YOU", "ALL", "CAN", "HER", "WAS", "ONE", "OUR", "OUT",
    "KEY", "KEYS", "PRIVATE", "HALF", "BETTER", "ENTER", "CHOICE", "LAST", "FIRST", "HINT", "COMMAND",
    "PASSWORD", "WORDS", "BEFORE", "MATRIX", "LIST", "GENESIS", "YIN", "YANG", "CAUSALITY", "COSMIC",
    "DUALITY", "PRIME", "PRIMES", "PAGE", "BOOK", "ALPHA", "OMEGA", "SECRET", "HASH", "OPEN", "HEX",
    "BYTES", "DECIMAL", "BINARY", "SALT", "AES", "SEED", "FLOWER", "CONCRETE", "SURFACE", "FUND",
)


def find_words(s: str) -> list[str]:
    """Detecta palabras inglesas >= 4 letras en una cadena."""
    u = s.upper()
    return [w for w in COMMON_WORDS if len(w) >= 4 and w in u]


def mean_std(xs: list[float]) -> tuple[float, float]:
    """Calcula media y desviacion estandar poblacional."""
    mu = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - mu) ** 2 for x in xs) / len(xs))
    return mu, sd


def build_polybius_alpha(keyword: str, omit: str = "J") -> str:
    """Construye alfabeto Polybius de 25 letras (sin J o sin Q)."""
    base = "ABCDEFGHIKLMNOPQRSTUVWXYZ" if omit == "J" else "ABCDEFGHIJKLMNOPRSTUVWXYZ"
    seen: set[str] = set()
    out: list[str] = []
    for ch in keyword.upper() + base:
        if ch == "J" and omit == "J":
            ch = "I"
        if ch in base and ch not in seen:
            seen.add(ch)
            out.append(ch)
    return "".join(out)


def coupling_91(k91: str, dbbi: str) -> dict[str, tuple[str, bytes]]:
    """Aplica acoplamientos mod-26 y ASCII +/-/^ entre clave de 91 chars y dbbi (91)."""
    d08 = [ord(c) - 97 for c in dbbi]
    d19 = [ord(c) - 96 for c in dbbi]
    d_ord = [ord(c) for c in dbbi]
    k_ord = [ord(c) for c in k91]
    out: dict[str, tuple[str, bytes]] = {}

    if all(("a" <= c <= "z") or ("0" <= c <= "9") for c in k91):
        k26 = [ord(c) - 97 if "a" <= c <= "z" else int(c) for c in k91]
        for lbl, vals in [
            ("add26_08", [(a + b) % 26 for a, b in zip(k26, d08)]),
            ("sub26_08", [(a - b) % 26 for a, b in zip(k26, d08)]),
            ("rev26_08", [(b - a) % 26 for a, b in zip(k26, d08)]),
            ("add26_19", [(a + b) % 26 for a, b in zip(k26, d19)]),
            ("sub26_19", [(a - b) % 26 for a, b in zip(k26, d19)]),
            ("rev26_19", [(b - a) % 26 for a, b in zip(k26, d19)]),
        ]:
            s = "".join(chr(97 + v) for v in vals)
            out[lbl] = (s, s.encode("ascii"))

    for lbl, bs in [
        ("ord_add_08", bytes((a + b) % 256 for a, b in zip(k_ord, d08))),
        ("ord_sub_08", bytes((a - b) % 256 for a, b in zip(k_ord, d08))),
        ("ord_xor_08", bytes(a ^ b for a, b in zip(k_ord, d08))),
        ("ord_add_19", bytes((a + b) % 256 for a, b in zip(k_ord, d19))),
        ("ord_sub_19", bytes((a - b) % 256 for a, b in zip(k_ord, d19))),
        ("ord_xor_19", bytes(a ^ b for a, b in zip(k_ord, d19))),
        ("ord_xor_dbbi", bytes(a ^ b for a, b in zip(k_ord, d_ord))),
        ("ord_sub_dbbi", bytes((a - b) % 256 for a, b in zip(k_ord, d_ord))),
    ]:
        out[lbl] = (bs.decode("latin1"), bs)
    return out


def section0_controls(
    soup: dict[str, str], qg: dict[str, float], floor: float
) -> dict[str, tuple[float, float, float]]:
    """[0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance)."""
    print("=" * 94)
    print("=== [0] CONTROLES POSITIVOS Y ABLACIONES (/strict-compliance) ===")
    print("=" * 94)

    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), sha_hex(PHASE2_ANS).encode("ascii"), md="sha256"
    )
    res_p3 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase3.txt"), sha_hex(PHASE31_ANS).encode("ascii"), md="sha256"
    )
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"), sha_hex(PHASE32_ANS).encode("ascii"), md="sha256"
    )
    assert res_p2 and res_p2.get("racha") == 648
    assert res_p3 and res_p3.get("racha") == 4090 and sha_hex(PHASE31_ANS) == PHASE31_HASH
    assert res_p32 and res_p32.get("racha") == 447 and VIC149 in res_p32["pt"].decode("latin1")
    print(
        f"  [CTRL 1 PASS] ct_phase2={res_p2['racha']} | ct_phase3={res_p3['racha']} | "
        f"ct_phase32={res_p32['racha']} (VIC149 ok)"
    )

    assert len(soup["raw"]) == 1075
    assert decode_abba(soup["abba1"]) == b"matrixsumlist"
    assert decode_bigint_decimal(soup["AGDA"].translate(TRANS_19)) == b"lastwordsbeforearchichoice"
    assert decode_bigint_decimal(soup["CFOB"].translate(TRANS_19)) == b"thispassword"
    assert soup["p3_tag"] == "shabef" and "sha" + soup["p3_tag"][3:].translate(L2D) == "sha256"
    assert soup["p3_hint"] == "ourfirsthintisyourlastcommand"
    assert decode_abba(soup["abba2"]) == b"enter"
    assert soup["p4_tag"] == "shabefanstoo"
    assert len(K91_SOUP) == 91 == len(soup["dbbi"]) and len(K91_SHA256) == 91
    s661 = soup["dbbi"] + soup["faed"]
    t_be = tokenize_escapes(s661, {"b", "e"})
    t_4 = tokenize_escapes(s661, {"b", "e", "g", "i"})
    assert len(s661) == 661 and len(t_be) == 532 and len(set(t_be)) == 25 and len(t_4) == 429
    print(
        f"  [CTRL 2 PASS] Sopa 1075B decodificada | sum(6 bloques)={len(K91_SOUP)}==len(dbbi) | "
        f"S661=661 -> 2-esc(b,e)=532 (25 unicos), 4-esc=429"
    )

    mut_agda = ("c" if soup["AGDA"][0] != "c" else "b") + soup["AGDA"][1:]
    mut_agda_b = decode_bigint_decimal(mut_agda.translate(TRANS_19))
    assert ascii_metrics(mut_agda_b)[1] < len(mut_agda_b)
    assert gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), PHASE2_ANS.encode(), md="sha256") is None
    assert gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha_hex(PHASE2_ANS).encode(), md="md5") is None

    rng = random.Random(589)
    dbbi, faed = soup["dbbi"], soup["faed"]
    k_list = list(K91_SOUP)
    null_91_qg: list[float] = []
    for _ in range(200):
        rng.shuffle(k_list)
        cp = coupling_91("".join(k_list), dbbi)
        best_r = max(score_qg(cp[m][0], qg, floor) for m in ("add26_08", "sub26_08", "rev26_08", "sub26_19"))
        null_91_qg.append(best_r)

    alpha_j = build_polybius_alpha("", "J")
    eta_j = build_polybius_alpha("ETAOINSHRDLCUMWFGYPBVKJXZ", "J")
    uniq25 = sorted(set(t_be))
    uniq25_fdesc = [t for t, _ in sorted(Counter(t_be).items(), key=lambda kv: (-kv[1], kv[0]))]
    t_be_shuf = list(t_be)
    null_532_qg: list[float] = []
    null_532_eta: list[float] = []
    null_532_ic19: list[float] = []
    for _ in range(200):
        rng.shuffle(t_be_shuf)
        mp = dict(zip(uniq25, alpha_j))
        mp_eta = dict(zip(uniq25_fdesc, eta_j))
        null_532_qg.append(score_qg("".join(mp[t] for t in t_be_shuf), qg, floor))
        null_532_eta.append(score_qg("".join(mp_eta[t] for t in t_be_shuf), qg, floor))
        cols19 = [t_be_shuf[c::19] for c in range(19)]
        ics = [sum(v * (v - 1) for v in Counter(col).values()) / (len(col) * (len(col) - 1)) for col in cols19]
        null_532_ic19.append(sum(ics) / len(ics))

    f_list = list(faed)
    null_570_qg: list[float] = []
    for _ in range(200):
        rng.shuffle(f_list)
        k_cyc = ("".join(k_list) * 7)[:570]
        s_sub = "".join(chr(97 + ((ord(a) - 97) - (ord(b) - 97)) % 26) for a, b in zip(f_list, k_cyc))
        null_570_qg.append(score_qg(s_sub, qg, floor))

    stats = {
        "n91": (*mean_std(null_91_qg), max(null_91_qg)),
        "n532_qg": (*mean_std(null_532_qg), max(null_532_qg)),
        "n532_eta": (*mean_std(null_532_eta), max(null_532_eta)),
        "n532_ic19": (*mean_std(null_532_ic19), max(null_532_ic19)),
        "n570_qg": (*mean_std(null_570_qg), max(null_570_qg)),
    }
    print(
        f"  [ABL 1 PASS] Ablacion AGDA/shabef ok | MC 200x: "
        f"K91_QG={stats['n91'][0]:.3f}+/-{stats['n91'][1]:.3f} (max={stats['n91'][2]:.3f}) | "
        f"532_AZ={stats['n532_qg'][0]:.3f} (max={stats['n532_qg'][2]:.3f}), "
        f"532_ETA={stats['n532_eta'][0]:.3f} (max={stats['n532_eta'][2]:.3f}), "
        f"532_IC19={stats['n532_ic19'][0]:.4f} (max={stats['n532_ic19'][2]:.4f}) | "
        f"570_QG={stats['n570_qg'][0]:.3f} (max={stats['n570_qg'][2]:.3f})"
    )
    return stats


def section1_k91_soup(
    soup: dict[str, str],
    qg: dict[str, float],
    floor: float,
    stats: dict[str, tuple[float, float, float]],
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, int, str]],
) -> None:
    """[1] K91_soup (6 bloques = 91), grilla 7x13 vs dbbi, mascaras y 6!=720 permutaciones."""
    print("\n" + "=" * 94)
    print("=== [1] K91_soup (6 BLOQUES DE LA SOPA = 91 == len(dbbi)) Y 720 PERMUTACIONES ===")
    print("=" * 94)

    dbbi = soup["dbbi"]
    cum = 0
    for idx, blk in enumerate(BLOCKS_SOUP, 1):
        cum += len(blk)
        print(f"    Bloque {idx}: {blk!r:32s} len={len(blk):2d} | acum={cum:2d}")
    print(f"  K91_soup   = {K91_SOUP}")
    print(f"  K91_sha256 = {K91_SHA256}")

    # Grilla 7x13 lado a lado + mascaras
    rows_d = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    rows_k = [K91_SOUP[r * 13 : (r + 1) * 13] for r in range(7)]
    print("\n  [1.1] Grilla 7x13 dbbi vs K91_soup (muros C04, C06, C10 marcados entre []):")
    for r in range(7):
        rd = "".join(f"[{c}]" if ci in (4, 6, 10) else c for ci, c in enumerate(rows_d[r]))
        rk = "".join(f"[{c}]" if ci in (4, 6, 10) else c for ci, c in enumerate(rows_k[r]))
        print(f"    R{r}: dbbi={rd}  |  K91={rk}")

    walls_4610 = [i for i in range(91) if (i % 13) in (4, 6, 10)]
    walls_col = [r * 13 + c for c in (4, 6, 10) for r in range(7)]
    eichia_col = [i for i in walls_col if dbbi[i] != "b"]
    eichia_row = [i for i in walls_4610 if dbbi[i] != "b"]
    b_wall_idx = [i for i in walls_4610 if dbbi[i] == "b"]
    b_all_idx = [i for i, c in enumerate(dbbi) if c == "b"]
    e_all_idx = [i for i, c in enumerate(dbbi) if c == "e"]
    w_canon = [(4, 6, 10), (4, 6, 10), (4, 6, 7), (4, 6, 10), (4, 6, 10), (4, 6, 11), (0, 6, 11)]
    clean70_c4610 = "".join(K91_SOUP[i] for i in range(91) if i not in set(walls_4610))
    clean70_canon, _ = extract_clean70(rows_k, w_canon)

    masks = [
        ("walls_c4610_row(21)", walls_4610),
        ("walls_c4610_col(21)", walls_col),
        ("eichia_col(6)", eichia_col),
        ("eichia_row(6)", eichia_row),
        ("walls_b15(15)", b_wall_idx),
        ("all_b_cells(25)", b_all_idx),
        ("non_b_cells(66)", [i for i in range(91) if dbbi[i] != "b"]),
        ("all_e_cells(18)", e_all_idx),
    ]
    print("\n  [1.2] Proyeccion de K91_soup sobre las mascaras estructurales de dbbi:")
    for mname, idxs in masks:
        sub_d = "".join(dbbi[i] for i in idxs)
        sub_k = "".join(K91_SOUP[i] for i in idxs)
        sub_k_sha = "".join(K91_SHA256[i] for i in idxs)
        print(f"    {mname:20s}: dbbi={sub_d!r:28s} -> K91={sub_k!r} | sha={sub_k_sha!r}")
        str_cands.update([sub_k, sub_k_sha, sub_k[::-1]])
        primary_cands.add(sub_k)
    print(f"    clean70_c4610(70)   : {clean70_c4610}")
    print(f"    clean70_canon(70)   : {clean70_canon}")
    str_cands.update([clean70_c4610, clean70_canon, K91_SOUP, K91_SHA256, K91_ANSTOO])
    primary_cands.update([K91_SOUP, K91_SHA256, K91_ANSTOO, clean70_c4610, clean70_canon])

    # Acoplamientos directos canonicos + mascaras
    print("\n  [1.3] Acoplamientos deterministicos K91_soup / K91_sha256 <-> dbbi (mod 26 y ASCII +/-/^):")
    canon_res: list[tuple[float, str, str]] = []
    for kname, kval in [("K91_soup", K91_SOUP), ("K91_sha256", K91_SHA256), ("K91_anstoo", K91_ANSTOO)]:
        cp = coupling_91(kval, dbbi)
        for op_lbl, (s_out, b_out) in cp.items():
            check_secp_windows(b_out, f"{kname}:{op_lbl}", secp_hits)
            byte_cands.add(b_out)
            r_pr, pr_cnt, az, run = ascii_metrics(b_out)
            qv = score_qg(s_out, qg, floor) if az >= 60 else -99.0
            words = find_words(s_out) if pr_cnt >= 60 else []
            if pr_cnt == 91:
                str_cands.add(s_out)
                primary_cands.add(s_out)
            if op_lbl.startswith(("add26", "sub26", "rev26")):
                canon_res.append((qv, f"{kname}:{op_lbl}", s_out))
                for mname, idxs in masks[:6]:
                    sub_m = "".join(s_out[i] for i in idxs)
                    str_cands.add(sub_m)
                sub_70 = "".join(s_out[i] for i in range(91) if i not in set(walls_4610))
                str_cands.add(sub_70)
            if kname == "K91_soup" and op_lbl in (
                "add26_08", "sub26_08", "rev26_08", "add26_19", "sub26_19", "rev26_19",
                "ord_add_08", "ord_sub_08", "ord_xor_08", "ord_xor_19", "ord_xor_dbbi",
            ):
                extra = f" words={words}" if words else ""
                print(
                    f"    {kname}:{op_lbl:12s} | pr={pr_cnt:2d}/91 run={run:2d} QG={qv:6.2f} | "
                    f"{b_out[:48]!r}{extra}"
                )

    # Busqueda exhaustiva sobre las 6! = 720 permutaciones de los 6 bloques
    perm_top: list[tuple[float, str, str, list[str]]] = []
    perm_byte_top: list[tuple[float, int, str, bytes]] = []
    best_match_cnt = (0, "")
    for p_idx, perm in enumerate(itertools.permutations(BLOCKS_SOUP)):
        kp = "".join(perm)
        matches = sum(a == b for a, b in zip(kp, dbbi))
        if matches > best_match_cnt[0]:
            best_match_cnt = (matches, "|".join(b[:6] for b in perm))
        str_cands.add(kp)
        cp = coupling_91(kp, dbbi)
        for op_lbl, (s_out, b_out) in cp.items():
            if op_lbl.startswith(("add26", "sub26", "rev26")):
                qv = score_qg(s_out, qg, floor)
                ws = find_words(s_out)
                perm_top.append((qv, f"perm#{p_idx:03d}[{'+'.join(b[:3] for b in perm)}]:{op_lbl}", s_out, ws))
            else:
                r_pr, _, az, run = ascii_metrics(b_out)
                if r_pr == 1.0 and az >= 80:
                    qv_b = score_qg(s_out, qg, floor)
                    perm_byte_top.append((qv_b, run, f"perm#{p_idx:03d}:{op_lbl}", b_out))

    # Tambien 720 permutaciones con 'sha256' en lugar de 'shabef'
    for p_idx, perm in enumerate(itertools.permutations(BLOCKS_SHA256)):
        kp = "".join(perm)
        str_cands.add(kp)
        cp = coupling_91(kp, dbbi)
        for op_lbl, (s_out, b_out) in cp.items():
            r_pr, _, az, run = ascii_metrics(b_out)
            if r_pr == 1.0 and az >= 75:
                perm_byte_top.append((score_qg(s_out, qg, floor), run, f"permSha#{p_idx:03d}:{op_lbl}", b_out))

    perm_top.sort(key=lambda t: t[0], reverse=True)
    perm_byte_top.sort(key=lambda t: (t[0], t[1]), reverse=True)
    for _, _, s_out, _ in perm_top[:30]:
        str_cands.add(s_out)
        primary_cands.add(s_out)
    for _, _, _, b_out in perm_byte_top[:15]:
        byte_cands.add(b_out)

    mu91, sd91, mx91 = stats["n91"]
    top_z = (perm_top[0][0] - mu91) / max(1e-9, sd91)
    print(
        f"\n  [1.4] 720 Permutaciones x acoplamientos vs MC nulo (mean={mu91:.3f}+/-{sd91:.3f}, max={mx91:.3f}):"
    )
    print(f"    Max match directo K91_perm == dbbi: {best_match_cnt[0]}/91 ({best_match_cnt[1]})")
    for qv, lbl, s_out, ws in perm_top[:5]:
        print(f"    QG={qv:7.3f} (z={(qv-mu91)/max(1e-9,sd91):+5.2f}) [{lbl:44s}] -> {s_out[:48]!r} words={ws}")
    if perm_byte_top:
        print("    Top 3 ASCII Byte Ops (720 perms):")
        for qv, run, lbl, b_out in perm_byte_top[:3]:
            print(f"      QG={qv:7.3f} run={run:2d} [{lbl:32s}] -> {b_out[:48]!r}")


def section2_shabef_digit_letter(
    soup: dict[str, str],
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, int, str]],
) -> None:
    """[2] Regla `shabef` = `sha256` (`b=2,e=5,f=6`) y traduccion `0..9 <-> o,a..i`."""
    print("\n" + "=" * 94)
    print("=== [2] REGLA `shabef` = `sha256` (b=2,e=5,f=6) Y TRADUCCION `0..9 <-> o,a..i` ===")
    print("=" * 94)

    assert "sha256".translate(D2L) == "shabef"
    assert "479484".translate(D2L) == "dgidhd"
    msl_d2l = MSL_DEC.translate(D2L)
    assert msl_d2l.translate(L2D) == MSL_DEC
    print(
        f"  Verificacion literal: 'sha256'->'{'sha256'.translate(D2L)}' | "
        f"'shabefanstoo' -> 'sha256anstoo' / 'sha256anst00' | "
        f"'479484'->'{'479484'.translate(D2L)}' | MSL_DEC(31d)->'{msl_d2l}'"
    )

    canon_terms = [
        "479484", "484479", MSL_DEC, MSL_ROW_DEC, MSL_COL_DEC, "matrixsumlist",
        "causality", "lastwordsbeforearchichoice", "thispassword",
        "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand", "enter",
        "ciaobellao", "ciaobella0", "yinyang", "shabef", "sha256",
        "shabefanstoo", "sha256anstoo", "sha256anst00", "anstoo", "anst00",
        "8686", "963", "11110", PHASE0_TEXT, PHASE1_ANS, PHASE31_ANS, PHASE32_ANS,
        M91, M52, "cosmicduality", "salphaseion", "half", "betterhalf",
        "yellowblueprimes", K91_SOUP, K91_SHA256, K91_ANSTOO,
        "479484matrixsumlistciaobellao", "dgidhdmatrixsumlistciaobellao",
        "479484matrixsumlistciaobellaoyinyang",
    ]

    d2l_dec_hits = 0
    for t in canon_terms:
        t_d2l = t.translate(D2L)
        t_l2d = t.translate(L2D)
        t_o0 = t.replace("o", "0")
        for v in {t, t_d2l, t_l2d, t_o0}:
            hx = sha_hex(v)
            rw = sha_raw(v)
            dec_s = str(int(hx, 16))
            hx_d2l = hx.translate(D2L)
            dec_d2l = dec_s.translate(D2L)
            if soup["dbbi"] in dec_d2l or soup["faed"] in dec_d2l:
                d2l_dec_hits += 1
            str_cands.update([
                v, hx, sha_hex(hx), hx_d2l, sha_hex(hx_d2l),
                dec_s, dec_d2l, sha_hex(dec_d2l),
            ])
            primary_cands.update([v, hx, hx_d2l, dec_d2l, sha_hex(hx_d2l), sha_hex(dec_d2l)])
            byte_cands.add(rw)
            check_secp_windows(rw, f"s2:{v[:20]}", secp_hits)

    # Regla combinada `sha256(hint) + sha256(ans)` con traduccion `0..9 <-> o,a..i`
    hints = [
        "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
        "lastwordsbeforearchichoice", "thispassword", "matrixsumlist",
        MSL_DEC, "causality", PHASE1_ANS, PHASE0_TEXT, "shabef", "sha256",
    ]
    answers = [
        "479484", "dgidhd", MSL_DEC, MSL_DEC.translate(D2L), "causality",
        "lastwordsbeforearchichoice", "thispassword", "ourfirsthintisyourlastcommand",
        "enter", "ciaobellao", "ciaobella0", "yinyang", "8686", "shabefanstoo",
        "sha256anstoo", "sha256anst00", "anstoo", PHASE31_ANS, PHASE32_ANS,
        "cosmicduality", "salphaseion", "479484matrixsumlistciaobellao",
        "dgidhdmatrixsumlistciaobellao", K91_SOUP, K91_SHA256,
    ]

    pair_cands = 0
    for h in hints:
        h_vars = list(dict.fromkeys([h, h.translate(D2L), h.translate(L2D), h.replace("o", "0")]))
        for a in answers:
            a_vars = list(dict.fromkeys([a, a.translate(D2L), a.translate(L2D), a.replace("o", "0")]))
            # Variantes primarias (h, a) y (d2l(h), d2l(a))
            for hv, av in [(h, a), (h.translate(D2L), a.translate(D2L)), (h.translate(L2D), a.translate(L2D))]:
                hh, ha = sha_hex(hv), sha_hex(av)
                dh = str(int(hh, 16)).translate(D2L)
                da = str(int(ha, 16)).translate(D2L)
                combos = [
                    hh + ha,
                    (hh + ha).translate(D2L),
                    hh.translate(D2L) + ha.translate(D2L),
                    dh + da,
                    hh + "enter" + ha,
                    (hh + "enter" + ha).translate(D2L),
                    f"{hv}{av}".translate(D2L),
                ]
                for c in combos:
                    str_cands.add(c)
                    str_cands.add(sha_hex(c))
                    if h in (
                        "ourfirsthintisyourlastcommand", "lastwordsbeforearchichoice",
                        "thispassword", "matrixsumlist", MSL_DEC, "causality",
                    ) and a in (
                        "479484", "dgidhd", MSL_DEC, "causality", "lastwordsbeforearchichoice",
                        "thispassword", "ourfirsthintisyourlastcommand", "enter", "ciaobellao",
                        "yinyang", "shabefanstoo", "sha256anstoo", "sha256anst00",
                    ):
                        primary_cands.add(c)
                    pair_cands += 2
            # Tambien para pares canonicos exactos, probar o->0 cruzado
            if h in ("ourfirsthintisyourlastcommand", "lastwordsbeforearchichoice", "thispassword"):
                for hv in h_vars:
                    for av in a_vars:
                        c2 = sha_hex(hv) + sha_hex(av)
                        str_cands.update([c2, sha_hex(c2), c2.translate(D2L), sha_hex(c2.translate(D2L))])
                        primary_cands.update([c2, c2.translate(D2L)])

    print(f"  Terminos canonicos procesados: {len(canon_terms)} | Coincidencias exactas dbbi/faed en dec_d2l: {d2l_dec_hits}")
    print(f"  Combinaciones (hint, ans) con `0..9 <-> o,a..i` generadas: {pair_cands}")
    print(f"  Muestra sha_hex('479484').translate(D2L)  = {sha_hex('479484').translate(D2L)}")
    print(f"  Muestra sha_hex('dgidhd')                 = {sha_hex('dgidhd')}")
    print(f"  Muestra dec_d2l('479484')[:64]            = {str(int(sha_hex('479484'), 16)).translate(D2L)[:64]}")


def section3_s661_grids_and_faed_couplings(
    soup: dict[str, str],
    qg: dict[str, float],
    floor: float,
    stats: dict[str, tuple[float, float, float]],
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, int, str]],
) -> None:
    """[3] S661 2-esc(b,e)=532 (Polybius 5x5) & 4-esc=429 (33x13), y faed vs 6*K91_soup / H576_d2l."""
    print("\n" + "=" * 94)
    print("=== [3] S661: 532 TOKENS (POLYBIUS 5x5), 429 (33x13) Y faed <-> 6*K91 / H576_d2l ===")
    print("=" * 94)

    dbbi, faed = soup["dbbi"], soup["faed"]
    s661 = dbbi + faed
    clean70_c4610 = "".join(dbbi[i] for i in range(91) if (i % 13) not in (4, 6, 10))
    s640_c4610 = clean70_c4610 + faed

    t_be = tokenize_escapes(s661, {"b", "e"})
    t_4 = tokenize_escapes(s661, {"b", "e", "g", "i"})
    t_4_640 = tokenize_escapes(s640_c4610, {"b", "e", "g", "i"})
    assert len(t_be) == 532 and len(t_4) == 429 and len(t_4_640) == 416

    def grid_ic(seq: list[str], rows: int, cols: int) -> tuple[float, float]:
        mat = [seq[r * cols : (r + 1) * cols] for r in range(rows)]
        col_ics = [index_of_coincidence([mat[r][c] for r in range(rows)]) for c in range(cols)]
        row_ics = [index_of_coincidence(mat[r]) for r in range(rows)]
        return sum(col_ics) / len(col_ics), sum(row_ics) / len(row_ics)

    print("  [3.1] IC estructural en grillas exactas de tokens (sin sobreajuste):")
    for lbl, seq, shapes in [
        ("2-esc(b,e) S661=532", t_be, [(14, 38), (38, 14), (28, 19), (19, 28), (7, 76), (76, 7)]),
        ("4-esc(begi) S661=429", t_4, [(33, 13), (13, 33)]),
        ("4-esc(begi) S640=416", t_4_640, [(32, 13), (13, 32), (16, 26), (26, 16)]),
    ]:
        parts = []
        for r, c in shapes:
            cic, ric = grid_ic(seq, r, c)
            parts.append(f"{r}x{c}:col={cic:.4f}/row={ric:.4f}")
        print(f"    {lbl:22s} | " + " | ".join(parts))

    # Polybius 5x5 sobre los 25 tokens unicos de 2-esc(b,e)
    cnt_be = Counter(t_be)
    uniq_lex = sorted(cnt_be)
    uniq_sbe = [t for t in uniq_lex if len(t) == 1] + [t for t in uniq_lex if t.startswith("b")] + [t for t in uniq_lex if t.startswith("e")]
    uniq_bes = [t for t in uniq_lex if t.startswith("b")] + [t for t in uniq_lex if t.startswith("e")] + [t for t in uniq_lex if len(t) == 1]
    uniq_first = list(dict.fromkeys(t_be))
    uniq_fdesc = [t for t, _ in sorted(cnt_be.items(), key=lambda kv: (-kv[1], kv[0]))]
    uniq_fasc = [t for t, _ in sorted(cnt_be.items(), key=lambda kv: (kv[1], kv[0]))]

    tok_orders = [
        ("lex", uniq_lex),
        ("s_b_e", uniq_sbe),
        ("b_e_s", uniq_bes),
        ("first", uniq_first),
        ("fdesc", uniq_fdesc),
        ("fasc", uniq_fasc),
        ("revlex", uniq_lex[::-1]),
    ]
    kw_specs = [
        ("AZ", ""),
        ("K91", K91_SOUP),
        ("lastwords", "lastwordsbeforearchichoice"),
        ("msl", "matrixsumlist"),
        ("ourfirst", "ourfirsthintisyourlastcommand"),
        ("thispw", "thispassword"),
        ("causality", "causality"),
        ("ETAOIN", "ETAOINSHRDLCUMWFGYPBVKJXZ"),
    ]
    poly_alphas = [(f"{kname}_{omit}", build_polybius_alpha(kw, omit)) for kname, kw in kw_specs for omit in ("J", "Q")]

    poly_res: list[tuple[float, str, str, list[str]]] = []
    for oname, t_ord in tok_orders:
        for aname, alpha in poly_alphas:
            mp = dict(zip(t_ord, alpha))
            s532 = "".join(mp[t] for t in t_be)
            readings = [("lin", s532), ("rev", s532[::-1])]
            for r, c in [(14, 38), (38, 14), (28, 19), (19, 28), (7, 76)]:
                grid = [s532[i * c : (i + 1) * c] for i in range(r)]
                readings.append((f"{r}x{c}_col", "".join(grid[rr][cc] for cc in range(c) for rr in range(r))))
                readings.append((f"{r}x{c}_bou", "".join(row if idx % 2 == 0 else row[::-1] for idx, row in enumerate(grid))))
            for rlbl, txt in readings:
                qv = score_qg(txt, qg, floor)
                ws = find_words(txt) if qv > -7.2 else []
                poly_res.append((qv, f"{oname}:{aname}:{rlbl}", txt, ws))

    poly_res.sort(key=lambda t: t[0], reverse=True)
    for _, _, txt, _ in poly_res[:25]:
        str_cands.update([txt, txt.lower(), sha_hex(txt.lower())])
        primary_cands.add(txt.lower())

    # Tambien anadir lecturas de 4-esc(b,e,g,i) 429 (33x13) y S640 416 (32x13)
    for seq, shapes in [(t_4, [(33, 13), (13, 33)]), (t_4_640, [(32, 13), (16, 26)])]:
        str_cands.update(["".join(seq), "-".join(seq)])
        for r, c in shapes:
            col_seq = [seq[rr * c + cc] for cc in range(c) for rr in range(r)]
            str_cands.update(["".join(col_seq), "-".join(col_seq)])

    mu532, sd532, mx532 = stats["n532_qg"]
    mu_eta, sd_eta, mx_eta = stats["n532_eta"]
    mu_ic, sd_ic, mx_ic = stats["n532_ic19"]
    ic19_obs = grid_ic(t_be, 28, 19)[0]
    poly_kw = [row for row in poly_res if "ETAOIN" not in row[1]]
    poly_eta = [row for row in poly_res if "ETAOIN" in row[1]]
    print(
        f"  [3.2] Polybius 5x5 sobre 532 tokens (112 alfabetos x 12 lecturas = {len(poly_res)}): "
        f"IC19_obs={ic19_obs:.4f} vs MC={mu_ic:.4f}+/-{sd_ic:.4f} (z={(ic19_obs-mu_ic)/max(1e-9,sd_ic):+.2f})"
    )
    print(f"    [A] Alfabetos Keyword/AZ (MC_AZ={mu532:.3f}+/-{sd532:.3f}, max={mx532:.3f}):")
    for qv, lbl, txt, ws in poly_kw[:4]:
        print(f"      QG={qv:7.3f} (z={(qv-mu532)/max(1e-9,sd532):+5.2f}) [{lbl:32s}] -> {txt[:52]!r} words={ws}")
    print(f"    [B] Alfabetos ETAOIN (MC_ETA={mu_eta:.3f}+/-{sd_eta:.3f}, max={mx_eta:.3f}):")
    for qv, lbl, txt, ws in poly_eta[:4]:
        print(f"      QG={qv:7.3f} (z={(qv-mu_eta)/max(1e-9,sd_eta):+5.2f}) [{lbl:32s}] -> {txt[:52]!r} words={ws}")

    # [3.3] faed (570) vs 6*K91_soup (546+24) y H576 (9x64=576 -> 0..9->o,a..i)
    print("\n  [3.3] Acoplamiento faed (570) <-> 6*K91_soup (546+24) y cadenas H576 (`0..9->o,a..i`):")
    chains_9 = [
        ("soup9_shabef", [
            "matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "shabef",
            "ourfirsthintisyourlastcommand", "enter", "shabefanstoo", MSL_DEC, "ciaobellao",
        ]),
        ("soup9_sha256", [
            "matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "sha256",
            "ourfirsthintisyourlastcommand", "enter", "sha256anstoo", MSL_DEC, "ciaobellao",
        ]),
        ("soup9_479484", [
            "matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "shabef",
            "ourfirsthintisyourlastcommand", "enter", "shabefanstoo", "479484", "ciaobellao",
        ]),
        ("soup9_phases", [
            "theseedisplanted", PHASE1_ANS, "causality", PHASE31_ANS, PHASE32_ANS,
            "matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "ourfirsthintisyourlastcommand",
        ]),
    ]

    keystreams_570: list[tuple[str, str, str]] = [
        ("faed_vs_7xK91soup", faed, (K91_SOUP * 7)[:570]),
        ("faed[:546]_vs_6xK91soup", faed[:546], K91_SOUP * 6),
        ("faed[24:]_vs_6xK91soup", faed[24:], K91_SOUP * 6),
        ("faed_vs_7xK91sha", faed, (K91_SHA256 * 7)[:570]),
        ("S661_vs_8xK91soup", s661, (K91_SOUP * 8)[:661]),
    ]
    for cname, toks in chains_9:
        h576 = "".join(sha_hex(t) for t in toks)
        h576_d2l = h576.translate(D2L)
        h576_pre_d2l = "".join(sha_hex(t.translate(D2L)) for t in toks).translate(D2L)
        dec576_d2l = "".join(str(int(sha_hex(t), 16)) for t in toks).translate(D2L)
        assert len(h576_d2l) == 576
        for off in (0, 3, 6):
            keystreams_570.append((f"{cname}:hex_d2l[{off}:]", faed, h576_d2l[off : off + 570]))
            keystreams_570.append((f"{cname}:pred2l[{off}:]", faed, h576_pre_d2l[off : off + 570]))
        keystreams_570.append((f"{cname}:dec_d2l[0:]", faed, dec576_d2l[:570]))
        keystreams_570.append((f"{cname}:dec_d2l[6:]", faed, dec576_d2l[6:576]))

    f570_mod26: list[tuple[float, str, str]] = []
    f570_bytes: list[tuple[float, int, int, str, bytes]] = []
    max_exact_match = (0, "")
    for klbl, tgt, key in keystreams_570:
        matches = sum(a == b for a, b in zip(tgt, key))
        if matches > max_exact_match[0]:
            max_exact_match = (matches, klbl)
        t_ord = [ord(c) for c in tgt]
        k_ord = [ord(c) for c in key]
        t_08 = [ord(c) - 97 for c in tgt]
        k_26 = [ord(c) - 97 if "a" <= c <= "z" else int(c) for c in key]

        for op_lbl, vals in [
            ("add26", [(a + b) % 26 for a, b in zip(t_08, k_26)]),
            ("sub26", [(a - b) % 26 for a, b in zip(t_08, k_26)]),
            ("rev26", [(b - a) % 26 for a, b in zip(t_08, k_26)]),
        ]:
            s_out = "".join(chr(97 + v) for v in vals)
            qv = score_qg(s_out, qg, floor)
            f570_mod26.append((qv, f"{klbl}:{op_lbl}", s_out))

        for op_lbl, bs in [
            ("xor", bytes(a ^ b for a, b in zip(t_ord, k_ord))),
            ("sub", bytes((a - b) % 256 for a, b in zip(t_ord, k_ord))),
            ("rev", bytes((b - a) % 256 for a, b in zip(t_ord, k_ord))),
            ("sub_val", bytes((a - b) % 256 for a, b in zip(t_ord, k_26))),
            ("xor_val", bytes(a ^ b for a, b in zip(t_ord, k_26))),
        ]:
            check_secp_windows(bs, f"{klbl}:{op_lbl}", secp_hits)
            r_pr, pr_cnt, az, run = ascii_metrics(bs)
            f570_bytes.append((r_pr, run, az, f"{klbl}:{op_lbl}", bs))
            if r_pr == 1.0 and az >= 300:
                str_cands.add(bs.decode("ascii"))
            elif r_pr >= 0.85:
                byte_cands.add(bs)

    f570_mod26.sort(key=lambda t: t[0], reverse=True)
    f570_bytes.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    for _, _, s_out in f570_mod26[:12]:
        str_cands.update([s_out, sha_hex(s_out)])
        primary_cands.add(s_out)

    mu570, sd570, mx570 = stats["n570_qg"]
    print(f"    Max match exacto posicional contra faed: {max_exact_match[0]}/570 ({max_exact_match[1]})")
    print(f"    Top 5 mod-26 (MC mean={mu570:.3f}+/-{sd570:.3f}, max={mx570:.3f}):")
    for qv, lbl, s_out in f570_mod26[:5]:
        print(f"      QG={qv:7.3f} (z={(qv-mu570)/max(1e-9,sd570):+5.2f}) [{lbl:36s}] -> {s_out[:48]!r}")
    print("    Top 4 byte ops:")
    for r_pr, run, az, lbl, bs in f570_bytes[:4]:
        print(f"      {r_pr*100:5.1f}% run={run:3d} alpha={az:3d} [{lbl:36s}] -> {bs[:44]!r}")


def section4_oracle(
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, int, str]],
) -> tuple[int, int, int, int, float]:
    """[4] Evalua ~3,500-4,500 passphrases unicas en gsmg_oracle.py + SECP256K1."""
    print("\n" + "=" * 94)
    print("=== [4] ORACULO CRIPTOGRAFICO (`gsmg_oracle.py`) Y VERIFICACION SECP256K1 ===")
    print("=" * 94)

    pws_set: set[bytes] = set()
    for s in sorted(primary_cands):
        if 1 <= len(s) <= 800:
            b = s.encode("utf-8", errors="ignore")
            pws_set.add(b)
            pws_set.add(sha_hex(b).encode("ascii"))
    for b in sorted(byte_cands):
        if 1 <= len(b) <= 800:
            pws_set.add(b)
            pws_set.add(sha_hex(b).encode("ascii"))
    for s in sorted(str_cands):
        if len(pws_set) >= 4200:
            break
        if 1 <= len(s) <= 800:
            b = s.encode("utf-8", errors="ignore")
            pws_set.add(b)
            pws_set.add(sha_hex(b).encode("ascii"))

    pw_list = sorted(pws_set)
    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]
    n_evals = len(pw_list) * len(cts) * 2
    print(f"  Pool str={len(str_cands)} | bytes={len(byte_cands)} | primary={len(primary_cands)}")
    print(f"  Passphrases unicas evaluadas: {len(pw_list)} -> {n_evals} evals AES (3 CTs x 2 KDFs)")

    hits = 0
    t0 = time.time()
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:72]!r} -> {res}")
    dt = time.time() - t0
    print(f"  Oraculo finalizado en {dt:.2f}s | AES Hits={hits} | SECP256K1 Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), n_evals, hits, len(secp_hits), dt


def main() -> None:
    out_path = BASE_DIR / "out_exp589.txt"
    tee = TeeLogger(out_path)
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        soup = load_soup()
        qg, floor = load_quadgrams()
        stats = section0_controls(soup, qg, floor)

        str_cands: set[str] = set()
        byte_cands: set[bytes] = set()
        primary_cands: set[str] = set()
        secp_hits: list[tuple[str, int, str]] = []

        section1_k91_soup(soup, qg, floor, stats, str_cands, byte_cands, primary_cands, secp_hits)
        section2_shabef_digit_letter(soup, str_cands, byte_cands, primary_cands, secp_hits)
        section3_s661_grids_and_faed_couplings(
            soup, qg, floor, stats, str_cands, byte_cands, primary_cands, secp_hits
        )
        n_pws, n_evals, hits, n_secp, dt_eval = section4_oracle(
            str_cands, byte_cands, primary_cands, secp_hits
        )

        print("\n" + "=" * 94)
        print(
            f"EXP 589 FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} "
            f"| Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={n_secp}"
        )
        print("=" * 94)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
