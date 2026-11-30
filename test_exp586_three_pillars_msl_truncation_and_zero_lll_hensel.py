"""
EXP 586: Tres Pilares Deterministas sobre dbbi (91), clean70 (70), tok63 (63) y faed (570):
  [0] Controles Positivos y Ablacion (/strict-compliance + control positivo agda [6,31,51]).
  [1] PRUEBA 1: Procedimiento exacto matrixsumlist de Fase 3.1/3.2 (6108766549978798108108736759668)
      aplicado a dbbi (7x13, 13x7), clean70 (7x10, 10x7, 14x5) y faed (19x30, 30x19, 15x38, 10x57)
      en mapeos 1..9, 0..8, primes, mod 2 (+ BigInt->Hex->ASCII + 479484 / ciaobellao).
  [2] PRUEBA 2: Ruptura de 91 en 70 = 91 - 21 (C04,C06,C10 + C(13,3)=286 combinaciones),
      rebanadas contiguas y filtradas por muros de longitudes 70, 64, 63 y 21
      (hex/decimal directo, Base-9, Base-9 Biyectiva, Base-10).
  [3] PRUEBA 3: Inyeccion de cero ('0') letra por letra / pares / 19 tokens (3.A),
      posicion por posicion i=0..90 y C(91,2)=4095 pares (3.B),
      y 2-Adic Hensel Lifting + Reduccion Reticular LLL hacia ASCII 0x6c6c... (3.C).
  [4] Oraculo Criptografico AES (gsmg_oracle.py) + SECP256K1 (~2,000 passphrases).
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

import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import (
    GENESIS_14X14,
    extract_clean70,
)
from test_exp561_dbbi_msl_colperm_bijective9_autokey_and_9x9 import (
    bijective9_to_int,
    int_to_bijective9,
    int_to_min_bytes,
)
from test_exp583_deterministic_dbbi_matrixsumlist_agda_genesis import (
    LASTWORDS,
    M91,
    MSL_STR,
    PRIME_SET,
    TRANS_DEC,
    ascii_stats,
    decode_abba_bytes,
    decode_bigint_ascii,
    load_ct,
    load_soup,
    tokenize_dbbi,
)

TRANS_19 = str.maketrans("abcdefghio", "1234567890")
TRANS_08 = str.maketrans("abcdefghio", "0123456789")
MSL_GENESIS_DIGITS = "6108766549978798108108736759668"
AZ_SET = frozenset(range(97, 123))
PRINT_SET = frozenset(range(32, 127))


def map_string_array(s: str, mapping: str) -> np.ndarray:
    """Convierte cadena a..i en arreglo entero segun mapeo determinista."""
    if mapping == "1..9":
        return np.array([ord(c) - 96 for c in s], dtype=np.int64)
    if mapping == "0..8":
        return np.array([ord(c) - 97 for c in s], dtype=np.int64)
    if mapping == "primes":
        return np.array([1 if c in PRIME_SET else 0 for c in s], dtype=np.int64)
    if mapping == "mod2":
        return np.array([(ord(c) - 96) % 2 for c in s], dtype=np.int64)
    raise ValueError(f"Mapeo desconocido: {mapping}")


def lll_int(basis: list[list[int]], delta_num: int = 99, delta_den: int = 100) -> list[list[int]]:
    """Reduccion reticular LLL entera exacta (Cohen Alg. 2.6.7 / de Weger) sobre BigInts."""
    n = len(basis)
    m = len(basis[0])
    B = [list(row) for row in basis]
    d = [1] * (n + 1)
    lam = [[0] * n for _ in range(n)]

    for i in range(n):
        for j in range(i + 1):
            u = sum(B[i][t] * B[j][t] for t in range(m))
            for l in range(j):
                u = (d[l + 1] * u - lam[i][l] * lam[j][l]) // d[l]
            if j < i:
                lam[i][j] = u
            else:
                d[i + 1] = u

    k = 1
    while k < n:
        for j in range(k - 1, -1, -1):
            if abs(2 * lam[k][j]) > d[j + 1]:
                val = 2 * lam[k][j]
                den = 2 * d[j + 1]
                q = (val + d[j + 1]) // den if lam[k][j] >= 0 else -((-val + d[j + 1]) // den)
                if q != 0:
                    for t in range(m):
                        B[k][t] -= q * B[j][t]
                    for l in range(j):
                        lam[k][l] -= q * lam[j][l]
                    lam[k][j] -= q * d[j + 1]
        lhs = delta_den * (d[k + 1] * d[k - 1] + lam[k][k - 1] * lam[k][k - 1])
        rhs = delta_num * d[k] * d[k]
        if lhs >= rhs:
            k += 1
        else:
            B[k], B[k - 1] = B[k - 1], B[k]
            for j in range(k - 1):
                lam[k][j], lam[k - 1][j] = lam[k - 1][j], lam[k][j]
            mu = lam[k][k - 1]
            b_val = (d[k - 1] * d[k + 1] + mu * mu) // d[k]
            for i in range(k + 1, n):
                t = lam[i][k]
                lam[i][k] = (d[k + 1] * lam[i][k - 1] - mu * t) // d[k]
                lam[i][k - 1] = (mu * lam[i][k - 1] + d[k - 1] * t) // d[k]
            d[k] = b_val
            k = max(k - 1, 1)
    return B


def hensel_2adic_dfs(
    dig_str: str,
    target_len: int,
    max_w: int,
    valid_bytes: frozenset[int],
) -> tuple[int, list[tuple[list[int], bytes]], tuple[int, list[int], bytes]]:
    """
    Hensel lifting 2-adico exacto de derecha a izquierda:
    Como 10^m == 0 (mod 2^(8k)) para todo m >= 8k, los ultimos k bytes dependen
    exclusivamente de las posiciones con exponente m < 8k.
    """
    n = len(dig_str)
    x0 = int(dig_str, 10)
    deltas = [int(dig_str[i]) * (10 ** (n - 1 - i)) for i in range(n)]
    max_blk = (n - 1) // 8 + 1
    blocks_subs: dict[int, list[tuple[int, tuple[int, ...], int]]] = {}
    for k in range(1, max_blk + 1):
        blocks_subs[k] = []
    temp_blocks: dict[int, list[int]] = {k: [] for k in range(1, max_blk + 1)}
    for i in range(n):
        m = n - 1 - i
        temp_blocks[m // 8 + 1].append(i)
    for k, blk in temp_blocks.items():
        subs_k: list[tuple[int, tuple[int, ...], int]] = []
        for r in range(len(blk) + 1):
            for sub in itertools.combinations(blk, r):
                subs_k.append((r, sub, sum(deltas[idx] for idx in sub)))
        blocks_subs[k] = subs_k

    nodes = 0
    sols: list[tuple[list[int], bytes]] = []
    best_streak: tuple[int, list[int], bytes] = (0, [], b"")

    def dfs(k: int, cur_val: int, chosen: list[int], w_rem: int) -> None:
        nonlocal nodes, best_streak
        nodes += 1
        if k > max_blk:
            if cur_val > 0 and cur_val.bit_length() <= 8 * target_len:
                bs = cur_val.to_bytes(target_len, "big")
                if all(bs[target_len - 1 - b_idx] in valid_bytes for b_idx in range(k - 1, target_len)):
                    sols.append((sorted(chosen), bs))
                else:
                    streak = k - 1
                    while streak < target_len and bs[target_len - 1 - streak] in valid_bytes:
                        streak += 1
                    if streak > best_streak[0]:
                        best_streak = (streak, sorted(chosen), bs)
            return

        shift_k = 8 * (k - 1)
        for r, sub, d_sum in blocks_subs[k]:
            if r > w_rem:
                break
            nv = cur_val - d_sum
            if nv <= 0:
                continue
            if ((nv >> shift_k) & 0xFF) in valid_bytes:
                next_chosen = chosen + list(sub)
                if k > best_streak[0]:
                    nbytes = max(target_len, (nv.bit_length() + 7) // 8)
                    best_streak = (k, sorted(next_chosen), nv.to_bytes(nbytes, "big"))
                dfs(k + 1, nv, next_chosen, w_rem - r)

    dfs(1, x0, [], max_w)
    return nodes, sols, best_streak


def hensel_2adic_beam(
    dig_str: str,
    target_len: int,
    valid_bytes: frozenset[int],
    beam_width: int = 500,
) -> tuple[int, list[tuple[list[int], bytes]], tuple[int, list[int], bytes]]:
    """Beam search 2-adico sin limite de peso w, priorizando menor numero de ceros inyectados."""
    n = len(dig_str)
    x0 = int(dig_str, 10)
    deltas = [int(dig_str[i]) * (10 ** (n - 1 - i)) for i in range(n)]
    max_blk = (n - 1) // 8 + 1
    blocks: dict[int, list[int]] = {k: [] for k in range(1, max_blk + 1)}
    for i in range(n):
        m = n - 1 - i
        blocks[m // 8 + 1].append(i)

    beam: list[tuple[int, int, tuple[int, ...]]] = [(0, x0, ())]
    best_streak: tuple[int, list[int], bytes] = (0, [], b"")
    sols: list[tuple[list[int], bytes]] = []

    for k in range(1, target_len + 1):
        shift_k = 8 * (k - 1)
        blk = blocks.get(k, [])
        next_states: list[tuple[int, int, tuple[int, ...]]] = []
        seen_mod: set[int] = set()
        mod_k = 1 << (8 * k)

        if blk:
            sub_deltas = [
                (r, sub, sum(deltas[idx] for idx in sub))
                for r in range(len(blk) + 1)
                for sub in itertools.combinations(blk, r)
            ]
            for w_cnt, val, ch in beam:
                for r, sub, d_sum in sub_deltas:
                    nv = val - d_sum
                    if nv <= 0:
                        continue
                    if ((nv >> shift_k) & 0xFF) in valid_bytes:
                        key_m = nv & (mod_k - 1)
                        if key_m not in seen_mod or r <= 2:
                            seen_mod.add(key_m)
                            next_states.append((w_cnt + r, nv, ch + sub))
        else:
            for w_cnt, val, ch in beam:
                if ((val >> shift_k) & 0xFF) in valid_bytes:
                    next_states.append((w_cnt, val, ch))

        if not next_states:
            break
        next_states.sort(key=lambda t: (t[0], t[1]))
        beam = next_states[:beam_width]
        top_w, top_v, top_ch = beam[0]
        nbytes = max(target_len, (top_v.bit_length() + 7) // 8)
        best_streak = (k, sorted(top_ch), top_v.to_bytes(nbytes, "big"))

    if best_streak[0] == target_len:
        for _, val, ch in beam:
            if val.bit_length() <= 8 * target_len:
                bs = val.to_bytes(target_len, "big")
                if all(b in valid_bytes for b in bs):
                    sols.append((sorted(ch), bs))
    return len(beam), sols, best_streak


def solve_lll_zero_detector(
    dig_str: str,
    target_len: int,
    center_byte: int = 0x6C,
    delta_num: int = 99,
    delta_den: int = 100,
) -> list[dict[str, object]]:
    """
    Reduccion reticular LLL sobre la red Kannan generada por {d_i * 10^(N-1-i)},
    {-256^j} y el vector objetivo (X_0 - C_L) con centro ASCII 0x6c6c... (108).
    """
    n = len(dig_str)
    x0 = int(dig_str, 10)
    c_target = int.from_bytes(bytes([center_byte]) * target_len, "big")
    deltas = [int(dig_str[i]) * (10 ** (n - 1 - i)) for i in range(n)]

    w_x, w_e, w_t, w_eq = 13, 1, 13, 1000
    cols = n + target_len + 2
    basis: list[list[int]] = []
    for i in range(n):
        row = [0] * cols
        row[i] = w_x
        row[-1] = w_eq * deltas[i]
        basis.append(row)
    for j in range(target_len):
        row = [0] * cols
        row[n + j] = w_e
        row[-1] = -w_eq * (256**j)
        basis.append(row)
    trow = [0] * cols
    trow[n + target_len] = w_t
    trow[-1] = -w_eq * (x0 - c_target)
    basis.append(trow)

    red = lll_int(basis, delta_num=delta_num, delta_den=delta_den)
    results: list[dict[str, object]] = []
    for r_idx, r in enumerate(red):
        if abs(r[n + target_len]) == w_t and r[-1] == 0:
            sgn = 1 if r[n + target_len] > 0 else -1
            xs = [sgn * r[i] // w_x for i in range(n)]
            es = [sgn * r[n + j] // w_e for j in range(target_len)]
            is_bin = all(x in (0, 1) for x in xs)
            nz_pos = [i for i, x in enumerate(xs) if x == 1] if is_bin else [i for i, x in enumerate(xs) if x > 0]
            cand_str = "".join("0" if i in nz_pos else dig_str[i] for i in range(n))
            bs = decode_bigint_ascii(cand_str)
            pr, lo, blen, run = ascii_stats(bs)
            results.append(
                {
                    "row": r_idx,
                    "is_bin": is_bin,
                    "nz_pos": nz_pos,
                    "nz_all": sum(x != 0 for x in xs),
                    "max_abs_x": max(abs(x) for x in xs),
                    "max_abs_e": max(abs(e) for e in es),
                    "cand_str": cand_str,
                    "bytes": bs,
                    "pr": pr,
                    "lo": lo,
                    "len": blen,
                    "run": run,
                }
            )
    return results


def section0_controls(soup: dict[str, str]) -> None:
    """[0] Controles positivos reales, roundtrips nativos, control agda [6,31,51] y ablaciones."""
    print("=" * 92)
    print("=== [0] CONTROLES POSITIVOS Y ABLACION (/strict-compliance) ===")
    print("=" * 92)

    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p2 is not None and res_p2.get("racha") == 648
    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"), hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p32 is not None and res_p32.get("racha") == 447
    pw_p3 = b"1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
    res_p3 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase3.txt"), pw_p3, md="sha256")
    assert res_p3 is not None and res_p3.get("racha", 0) >= 100
    print(
        f"  [CTRL 1 PASS] ct_phase2 racha={res_p2['racha']} | ct_phase32 racha={res_p32['racha']} "
        f"| ct_phase3 racha={res_p3['racha']}"
    )

    dec_agda = decode_bigint_ascii(soup["agda"].translate(TRANS_DEC))
    dec_cfob = decode_bigint_ascii(soup["cfob"].translate(TRANS_DEC))
    dec_abba1 = decode_abba_bytes(soup["abba1"])
    dec_abba2 = decode_abba_bytes(soup["abba2"])
    assert dec_agda == LASTWORDS.encode("ascii")
    assert dec_cfob == b"thispassword"
    assert dec_abba1 == MSL_STR.encode("ascii")
    assert dec_abba2 == b"enter"

    # Verificacion de p3 y p4/M91 con metricas reales observadas en el repo
    assert soup["p3"][6:35] == "ourfirsthintisyourlastcommand"
    p3_dec_70 = str(int.from_bytes(b"ourfirsthintisyourlastcommand", "big"))
    assert len(p3_dec_70) == 70 and decode_bigint_ascii(p3_dec_70) == b"ourfirsthintisyourlastcommand"
    m91_52 = b"incaseyoumanagetocrackthistheprivatekeysbelongtohalf"
    assert M91.startswith(m91_52.decode("ascii"))
    m91_52_b9 = "".join(str(d) for d in int_to_bijective9(int.from_bytes(m91_52, "big")))
    assert len(m91_52_b9) == 131
    assert int_to_min_bytes(bijective9_to_int([int(c) for c in m91_52_b9]), "big") == m91_52

    G14 = np.array(GENESIS_14X14, dtype=np.int64)
    msl_gen = "".join(str(int(x)) for x in G14.sum(axis=1).tolist() + G14.sum(axis=0).tolist())
    assert msl_gen == MSL_GENESIS_DIGITS and len(msl_gen) == 31
    print(
        f"  [CTRL 2 PASS] Nativos: agda(63)->{dec_agda}, cfob(29)->{dec_cfob}, abba1(104)->{dec_abba1}, "
        f"abba2(40)->{dec_abba2}; p3(len={len(soup['p3'])})[6:35]->b'ourfirsthintisyourlastcommand'(b10=70d), "
        f"M91[:52]->b9_len={len(m91_52_b9)}; GENESIS_14X14 msl={msl_gen} (31d)"
    )

    # [CTRL 3] Control positivo de Prueba 3: agda con [6,31,51] corrompidos a '2' ('b')
    agda_digs = soup["agda"].translate(TRANS_DEC)
    z_idx = [i for i, ch in enumerate(agda_digs) if ch == "0"]
    assert z_idx == [6, 31, 51]
    agda_corrupt = "".join("2" if ch == "0" else ch for ch in agda_digs)
    pr_c, lo_c, n_c, _ = ascii_stats(decode_bigint_ascii(agda_corrupt))
    assert pr_c < 15

    nodes_h, sols_h, _ = hensel_2adic_dfs(agda_corrupt, 26, 3, AZ_SET)
    assert len(sols_h) == 1 and sols_h[0][0] == [6, 31, 51] and sols_h[0][1] == b"lastwordsbeforearchichoice"

    lll_res = solve_lll_zero_detector(agda_corrupt, 26, center_byte=0x6C, delta_num=99, delta_den=100)
    lll_exact = [r for r in lll_res if r["is_bin"] and r["lo"] == 26 and r["bytes"] == b"lastwordsbeforearchichoice"]
    assert len(lll_exact) == 1 and lll_exact[0]["nz_pos"] == [6, 31, 51]
    print(
        f"  [CTRL 3 PASS] Control positivo agda (corrupto '0'->'2', pr={pr_c}/{n_c}): "
        f"2-Adic Hensel ({nodes_h} nodos) y LLL (row={lll_exact[0]['row']}) recuperaron "
        f"exactamente {lll_exact[0]['nz_pos']} -> 26/26 ASCII ({lll_exact[0]['bytes']!r})!"
    )

    # [ABL 1] Ablaciones contrafactuales: mutacion aleatoria en agda + roundtrip Base-9 / Bijective-9
    rng = random.Random(42)
    rand_63 = "".join(str(rng.randint(1, 9)) for _ in range(63))
    _, r_sols_h, _ = hensel_2adic_dfs(rand_63, 26, 3, AZ_SET)
    r_lll = [r for r in solve_lll_zero_detector(rand_63, 26, 0x6C) if r["is_bin"] and r["lo"] == 26]
    assert len(r_sols_h) == 0 and len(r_lll) == 0

    ctrl_29 = b"GSMG_EXP586_BASE9_CTRL_29BYTE"
    b9_digs = int_to_bijective9(int.from_bytes(ctrl_29, "big"))
    assert 70 <= len(b9_digs) <= 74 and int_to_min_bytes(bijective9_to_int(b9_digs), "big") == ctrl_29
    shuf_b9 = list(b9_digs)
    rng.shuffle(shuf_b9)
    pr_sb9, _, n_sb9, _ = ascii_stats(int_to_min_bytes(bijective9_to_int(shuf_b9), "big"))
    assert pr_sb9 < 16
    print(
        f"  [ABL 1 PASS] Aleatorio 63d: Hensel(w<=3)={len(r_sols_h)} sols, LLL(bin,26/26)={len(r_lll)} sols; "
        f"Bijective-B9 29B ({len(b9_digs)}d) roundtrip exacto (shuffle -> {pr_sb9}/{n_sb9} imprimibles)."
    )


def register_candidate(
    label: str,
    bs: bytes,
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
    keep_bytes: bool = False,
    is_primary: bool = False,
) -> tuple[float, int, int, int]:
    """Evalua metricas ASCII/SECP256K1 sobre bytes y agrega candidatos de alta calidad."""
    if not bs:
        return 0.0, 0, 0, 0
    pr, lo, n, run = ascii_stats(bs)
    ratio = pr / max(1, n)
    if len(bs) >= 32:
        for off in range(len(bs) - 31):
            w = bs[off : off + 32]
            ok, who = gsmg_oracle.check_secp256k1_privkey(w)
            if ok:
                secp_hits.append((f"{label}@off{off}", str(who), w.hex()))
    if keep_bytes or ratio >= 0.72 or run >= 7 or len(bs) == 32:
        byte_cands.add(bs)
    if pr == n and 3 <= n <= 160:
        asc = bs.decode("ascii")
        str_cands.add(asc)
        if is_primary and n >= 6:
            primary_cands.add(asc)
    return ratio, run, lo, n


def section1_matrixsumlist_procedure(
    soup: dict[str, str],
    clean70_canon: str,
    clean70_c4610: str,
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
) -> None:
    """[1] PRUEBA 1: Procedimiento exacto matrixsumlist de Fase 3.1/3.2 sobre dbbi y faed."""
    print("\n" + "=" * 92)
    print("=== [1] PRUEBA 1: PROCEDIMIENTO EXACTO matrixsumlist (FASE 3.1/3.2) SOBRE dbbi Y faed ===")
    print("=" * 92)

    dbbi = soup["dbbi"]
    faed = soup["faed"]
    assert len(dbbi) == 91 and len(faed) == 570
    assert len(clean70_canon) == 70 and len(clean70_c4610) == 70

    shape_specs = [
        ("dbbi", dbbi, [(7, 13), (13, 7)]),
        ("clean70_canon", clean70_canon, [(7, 10), (10, 7), (14, 5)]),
        ("clean70_c4610", clean70_c4610, [(7, 10), (10, 7), (14, 5)]),
        ("faed", faed, [(19, 30), (30, 19), (15, 38), (10, 57)]),
    ]
    mappings = ["1..9", "0..8", "primes", "mod2"]

    ranked_msl: list[tuple[float, int, int, str, str, bytes]] = []
    uniq_msl_strs: set[str] = set()
    total_rules = 0

    for src_name, src_str, shapes in shape_specs:
        for mname in mappings:
            vec = map_string_array(src_str, mname)
            for R, C in shapes:
                mat = vec.reshape(R, C)
                rsums = [int(x) for x in mat.sum(axis=1)]
                csums = [int(x) for x in mat.sum(axis=0)]
                tot_s = int(mat.sum())
                alt_rc = "".join(
                    (str(rsums[k]) if k < R else "") + (str(csums[k]) if k < C else "")
                    for k in range(max(R, C))
                )
                rules = [
                    ("rsum", "".join(str(x) for x in rsums)),
                    ("csum", "".join(str(x) for x in csums)),
                    ("r+c", "".join(str(x) for x in rsums + csums)),
                    ("c+r", "".join(str(x) for x in csums + rsums)),
                    ("total", str(tot_s)),
                    ("alt_rc", alt_rc),
                ]
                for rname, s_dec in rules:
                    total_rules += 1
                    uniq_msl_strs.add(s_dec)
                    str_cands.add(s_dec)
                    if rname in ("r+c", "c+r", "rsum", "csum"):
                        for comb in (
                            f"479484{s_dec}ciaobellao",
                            f"479484{s_dec}ciaobellao8686",
                            f"479484{s_dec}",
                            f"{s_dec}ciaobellao",
                        ):
                            str_cands.add(comb)
                        if src_name in ("dbbi", "clean70_canon") and mname in ("1..9", "0..8"):
                            primary_cands.add(s_dec)

                    bs = decode_bigint_ascii(s_dec)
                    ratio, run, lo, n = register_candidate(
                        f"{src_name}:{R}x{C}:{mname}:{rname}",
                        bs,
                        str_cands,
                        byte_cands,
                        primary_cands,
                        secp_hits,
                        keep_bytes=(rname in ("r+c", "c+r") and mname in ("1..9", "0..8")),
                        is_primary=(rname == "r+c" and mname == "1..9"),
                    )
                    ranked_msl.append((ratio, run, lo, f"{src_name}:{R}x{C}:{mname}:{rname}", s_dec, bs))

                if src_name in ("dbbi", "clean70_canon", "faed") and mname == "1..9" and (R, C) in ((7, 13), (7, 10), (19, 30), (15, 38)):
                    print(
                        f"  [{src_name:13s} {R:2d}x{C:2d} {mname}] r+c ({len(rules[2][1]):3d}d): "
                        f"{rules[2][1][:66]}{'...' if len(rules[2][1]) > 66 else ''} | total={tot_s}"
                    )

    ranked_msl.sort(key=lambda t: (t[0], t[1], t[2], len(t[5])), reverse=True)
    print(f"\n  Total reglas evaluadas: {total_rules} | Cadenas decimales unicas: {len(uniq_msl_strs)}")
    print("  Top 10 decodificaciones int(s_dec)->bytes en Prueba 1:")
    for ratio, run, lo, lbl, s_dec, bs in ranked_msl[:10]:
        print(f"    {ratio*100:5.1f}% run={run:2d} lo={lo:2d} len={len(bs):3d} [{lbl:32s}] -> {bs[:48]!r}")


def section2_truncation_slices(
    soup: dict[str, str],
    clean70_canon: str,
    clean70_c4610: str,
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
) -> None:
    """[2] PRUEBA 2: Ruptura de 91 en 70=91-21, 64, 63 y 21 (Base-9, Bij-Base-9, Base-10, Hex)."""
    print("\n" + "=" * 92)
    print("=== [2] PRUEBA 2: RUPTURA 91 -> 70 (91-21), 64, 63 Y 21 (DIRECTO, B9, BIJ-B9, B10) ===")
    print("=" * 92)

    dbbi = soup["dbbi"]
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    slices: list[tuple[str, str]] = []

    # 1. clean70 canonico, uniforme C04,C06,C10, y las 4 variantes b-exactas + muros 21
    slices.append(("clean70_canon", clean70_canon))
    slices.append(("clean70_c4610", clean70_c4610))
    walls_canon = "".join(dbbi[r * 13 + c] for r in range(7) for c in ((4, 6, 10) if r < 5 else (4, 6, 11)))
    walls_c4610 = "".join(dbbi[r * 13 + c] for r in range(7) for c in (4, 6, 10))
    slices.append(("walls21_canon", walls_canon))
    slices.append(("walls21_c4610", walls_c4610))
    for r4w in ((3, 4, 10), (3, 4, 12), (3, 10, 12), (4, 10, 12)):
        w_cfg = [(4, 6, 10), (4, 6, 10), (4, 6, 7), (4, 6, 10), r4w, (4, 6, 11), (0, 6, 11)]
        s70, _ = extract_clean70(rows, w_cfg)
        slices.append((f"clean70_bexact_{''.join(map(str, r4w))}", s70))

    # 2. Todas las C(13,3) = 286 combinaciones de eliminar 3 columnas (91-21=70 y 21)
    comb3_count = 0
    for c1, c2, c3 in itertools.combinations(range(13), 3):
        comb3_count += 1
        drop_set = {c1, c2, c3}
        keep70_row = "".join(rows[r][c] for r in range(7) for c in range(13) if c not in drop_set)
        drop21_row = "".join(rows[r][c] for r in range(7) for c in (c1, c2, c3))
        slices.append((f"comb3_drop({c1},{c2},{c3}):70row", keep70_row))
        slices.append((f"comb3_wall({c1},{c2},{c3}):21row", drop21_row))
    assert comb3_count == 286

    # 3. Rebanadas contiguas de dbbi (91) de longitudes 70, 64, 63 y 21
    contig_counts: dict[int, int] = {}
    for L in (70, 64, 63, 21):
        contig_counts[L] = 91 - L + 1
        for start in range(91 - L + 1):
            slices.append((f"dbbi[{start}:{start+L}]", dbbi[start : start + L]))

    # 4. Rebanadas filtradas por muros (clean70_canon y clean70_c4610) de longitudes 64, 63 y 21
    wall_slice_counts: dict[int, int] = {}
    for cname, cstr in [("c70canon", clean70_canon), ("c70_4610", clean70_c4610)]:
        for L in (64, 63, 21):
            wall_slice_counts[L] = wall_slice_counts.get(L, 0) + (70 - L + 1)
            for start in range(70 - L + 1):
                slices.append((f"{cname}[{start}:{start+L}]", cstr[start : start + L]))

    ranked_decodes: list[tuple[float, int, int, str, bytes]] = []
    seen_pairs: set[tuple[str, str]] = set()
    by_len_best: dict[int, tuple[float, int, int, str, bytes]] = {}

    for lbl, s in slices:
        s19 = s.translate(TRANS_19)
        s08 = s.translate(TRANS_08)
        L = len(s)
        # Registrar formas directas canonicas / contiguas principales en oracle
        is_canon_slice = lbl.startswith("clean70_") or lbl.startswith("walls21_") or lbl.startswith("dbbi[")
        if is_canon_slice or L in (64, 63):
            str_cands.update([s, s19, s08])
        if lbl in ("clean70_canon", "clean70_c4610", "walls21_canon", "walls21_c4610"):
            primary_cands.update([s, s19, s08])

        decoders: list[tuple[str, bytes]] = []
        if ("b9_08", s) not in seen_pairs:
            seen_pairs.add(("b9_08", s))
            decoders.append(("b9_08", int_to_min_bytes(int(s08, 9), "big")))
        if ("bij9_19", s) not in seen_pairs:
            seen_pairs.add(("bij9_19", s))
            decoders.append(("bij9_19", int_to_min_bytes(bijective9_to_int([ord(c) - 48 for c in s19]), "big")))
        if ("b10_19", s) not in seen_pairs:
            seen_pairs.add(("b10_19", s))
            decoders.append(("b10_19", decode_bigint_ascii(s19)))
        if ("b10_08", s) not in seen_pairs:
            seen_pairs.add(("b10_08", s))
            decoders.append(("b10_08", decode_bigint_ascii(s08)))
        if L % 2 == 0 and ("hex19", s) not in seen_pairs:
            seen_pairs.add(("hex19", s))
            decoders.append(("hex19", bytes.fromhex(s19)))
            decoders.append(("hex08", bytes.fromhex(s08)))

        for dname, bs in decoders:
            ratio, run, lo, n = register_candidate(
                f"{lbl}:{dname}",
                bs,
                str_cands,
                byte_cands,
                primary_cands,
                secp_hits,
                keep_bytes=(lbl in ("clean70_canon", "clean70_c4610", "dbbi[0:64]", "dbbi[0:63]", "dbbi[0:70]")),
                is_primary=(lbl in ("clean70_canon", "clean70_c4610") and dname in ("b9_08", "bij9_19")),
            )
            ranked_decodes.append((ratio, run, lo, f"{lbl}:{dname}", bs))
            cur_best = by_len_best.get(L)
            if cur_best is None or (ratio, run, lo) > (cur_best[0], cur_best[1], cur_best[2]):
                by_len_best[L] = (ratio, run, lo, f"{lbl}:{dname}", bs)

    ranked_decodes.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    for _, _, _, lbl, bs in ranked_decodes[:60]:
        byte_cands.add(bs)

    print(
        f"  C(13,3)={comb3_count} combos | Rebanadas contiguas dbbi={contig_counts} "
        f"| Filtradas muros={wall_slice_counts} | Decodificaciones evaluadas={len(ranked_decodes)}"
    )
    print("  Mejor por longitud (70, 64, 63, 21):")
    for L in (70, 64, 63, 21):
        ratio, run, lo, lbl, bs = by_len_best[L]
        print(f"    L={L:2d}: {ratio*100:5.1f}% run={run:2d} lo={lo:2d} len={len(bs):2d} [{lbl:38s}] -> {bs[:44]!r}")
    print("  Top 10 global Prueba 2:")
    for ratio, run, lo, lbl, bs in ranked_decodes[:10]:
        print(f"    {ratio*100:5.1f}% run={run:2d} lo={lo:2d} len={len(bs):2d} [{lbl:38s}] -> {bs[:44]!r}")


def sensitivity_zero_scan(
    label: str,
    dig_str: str,
    byte_cands: set[bytes],
    str_cands: set[str],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
) -> dict[str, object]:
    """Evalua inyeccion de '0' posicion por posicion y todos los pares (i,j) sobre dig_str."""
    n = len(dig_str)
    base_bs = decode_bigint_ascii(dig_str)
    b_pr, b_lo, b_len, b_run = ascii_stats(base_bs)

    singles: list[tuple[float, int, int, int, int, bytes]] = []
    for i in range(n):
        cand = dig_str[:i] + "0" + dig_str[i + 1 :]
        bs = decode_bigint_ascii(cand)
        pr, lo, blen, run = ascii_stats(bs)
        singles.append((pr / max(1, blen), lo, run, pr, i, bs))

    pairs: list[tuple[float, int, int, int, int, int, bytes]] = []
    for i, j in itertools.combinations(range(n), 2):
        cand = dig_str[:i] + "0" + dig_str[i + 1 : j] + "0" + dig_str[j + 1 :]
        bs = decode_bigint_ascii(cand)
        pr, lo, blen, run = ascii_stats(bs)
        pairs.append((pr / max(1, blen), lo, run, pr, i, j, bs))

    s_ratios = np.array([t[0] for t in singles], dtype=float)
    s_lo = np.array([t[1] for t in singles], dtype=float)
    s_run = np.array([t[2] for t in singles], dtype=float)
    p_ratios = np.array([t[0] for t in pairs], dtype=float)
    p_lo = np.array([t[1] for t in pairs], dtype=float)
    p_run = np.array([t[2] for t in pairs], dtype=float)

    singles_sorted = sorted(singles, key=lambda t: (t[0], t[2], t[1]), reverse=True)
    pairs_sorted = sorted(pairs, key=lambda t: (t[0], t[2], t[1]), reverse=True)
    for ratio, lo, run, pr, i, bs in singles_sorted[:10]:
        register_candidate(f"{label}:pos({i})", bs, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=True)
    for ratio, lo, run, pr, i, j, bs in pairs_sorted[:15]:
        register_candidate(f"{label}:pair({i},{j})", bs, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=True)

    return {
        "base": (b_pr / max(1, b_len), b_pr, b_lo, b_len, b_run),
        "single_max_pr": float(s_ratios.max()),
        "single_mean_pr": float(s_ratios.mean()),
        "single_std_pr": float(s_ratios.std()),
        "single_min_pr": float(s_ratios.min()),
        "single_max_lo": int(s_lo.max()),
        "single_max_run": int(s_run.max()),
        "single_improve_cnt": int(np.sum(s_ratios > (b_pr / max(1, b_len)))),
        "pair_max_pr": float(p_ratios.max()),
        "pair_mean_pr": float(p_ratios.mean()),
        "pair_std_pr": float(p_ratios.std()),
        "pair_max_lo": int(p_lo.max()),
        "pair_max_run": int(p_run.max()),
        "pair_improve_cnt": int(np.sum(p_ratios > (b_pr / max(1, b_len)))),
        "top_singles": singles_sorted[:8],
        "top_pairs": pairs_sorted[:8],
    }


def section3_zero_injection_hensel_lll(
    soup: dict[str, str],
    clean70_canon: str,
    clean70_c4610: str,
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
) -> None:
    """[3] PRUEBA 3: 3.A Letras/Pares/Tokens -> '0', 3.B Posicion/Pares -> '0', 3.C Hensel & LLL."""
    print("\n" + "=" * 92)
    print("=== [3] PRUEBA 3: INYECCION DE CERO ('0'), HENSEL 2-ADICO Y REDUCCION RETICULAR LLL ===")
    print("=" * 92)

    dbbi = soup["dbbi"]
    tok63 = tokenize_dbbi(dbbi)
    uniq_toks = list(dict.fromkeys(tok63))
    assert len(tok63) == 63 and len(uniq_toks) == 19

    # --- 3.A: Letra por letra (9), Pares de letras (36), y 19 tokens de tok63 -> '0' ---
    print("  [3.A] Letra por letra (9), Pares (36) y 19 Tokens de tok63 -> '0':")
    ranked_3a: list[tuple[float, int, int, str, bytes]] = []
    letters_ai = "abcdefghi"

    for sname, s_orig in [("dbbi91", dbbi), ("clean70_canon", clean70_canon), ("clean70_c4610", clean70_c4610)]:
        d19 = s_orig.translate(TRANS_19)
        for ch in letters_ai:
            cand = "".join("0" if s_orig[idx] == ch else d19[idx] for idx in range(len(s_orig)))
            bs = decode_bigint_ascii(cand)
            ratio, run, lo, _ = register_candidate(
                f"3A:{sname}:{ch}->0", bs, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=(sname == "dbbi91")
            )
            ranked_3a.append((ratio, run, lo, f"{sname}:{ch}->0", bs))
        for c1, c2 in itertools.combinations(letters_ai, 2):
            cand = "".join("0" if s_orig[idx] in (c1, c2) else d19[idx] for idx in range(len(s_orig)))
            bs = decode_bigint_ascii(cand)
            ratio, run, lo, _ = register_candidate(
                f"3A:{sname}:{c1}{c2}->0", bs, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=False
            )
            ranked_3a.append((ratio, run, lo, f"{sname}:{c1}{c2}->0", bs))

    # Mapeos deterministas de tok63 (19 tokens -> digitos 1..9) y reemplazo de cada token por '0'
    tok_freq = {t: i for i, (t, _) in enumerate(Counter(tok63).most_common())}
    tok_maps = {
        "sum19_m9_1": {t: str(((sum(ord(c) - 96 for c in t) - 1) % 9) + 1) for t in uniq_toks},
        "second19": {t: str(ord(t[-1]) - 96) for t in uniq_toks},
        "first19": {t: str(ord(t[0]) - 96) for t in uniq_toks},
        "freq_m9_1": {t: str((tok_freq[t] % 9) + 1) for t in uniq_toks},
    }
    tok63_base_19 = tok_maps["sum19_m9_1"]
    tok63_digits = "".join(tok63_base_19[t] for t in tok63)

    for tm_name, tmap in tok_maps.items():
        for ut in uniq_toks:
            cand = "".join("0" if t == ut else tmap[t] for t in tok63)
            bs = decode_bigint_ascii(cand)
            ratio, run, lo, _ = register_candidate(
                f"3A:tok63({tm_name}):{ut}->0", bs, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=(tm_name == "sum19_m9_1")
            )
            ranked_3a.append((ratio, run, lo, f"tok63({tm_name}):{ut}->0", bs))
    # Tambien reemplazar ocurrencias del token ut en dbbi (91 chars) por '0'*len(ut)
    for ut in uniq_toks:
        cand_91 = "".join(("0" * len(t)) if t == ut else t.translate(TRANS_19) for t in tok63)
        bs = decode_bigint_ascii(cand_91)
        ratio, run, lo, _ = register_candidate(
            f"3A:dbbi_tok({ut})->0", bs, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=True
        )
        ranked_3a.append((ratio, run, lo, f"dbbi_tok({ut})->0", bs))

    ranked_3a.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    for _, _, _, _, bs in ranked_3a[:15]:
        byte_cands.add(bs)
    print(f"    Casos 3.A evaluados: {len(ranked_3a)} | Top 10:")
    for ratio, run, lo, lbl, bs in ranked_3a[:10]:
        print(f"      {ratio*100:5.1f}% run={run:2d} lo={lo:2d} len={len(bs):2d} [{lbl:32s}] -> {bs[:42]!r}")

    # --- 3.B: Posicion por posicion y pares de posiciones ---
    print("\n  [3.B] Curva de sensibilidad posicion-a-posicion y pares -> '0':")
    dbbi_19 = dbbi.translate(TRANS_19)
    dbbi_08 = dbbi.translate(TRANS_08)
    c70_19 = clean70_canon.translate(TRANS_19)
    c70_08 = clean70_canon.translate(TRANS_08)

    for s_lbl, dstr in [("dbbi91(1..9)", dbbi_19), ("dbbi91(0..8)", dbbi_08), ("clean70(1..9)", c70_19), ("clean70(0..8)", c70_08)]:
        st = sensitivity_zero_scan(s_lbl, dstr, byte_cands, str_cands, primary_cands, secp_hits)
        b_rat, b_pr, b_lo, b_len, b_run = st["base"]
        print(
            f"    [{s_lbl:14s}] Base: {b_pr}/{b_len} ({b_rat*100:4.1f}%) lo={b_lo:2d} run={b_run:2d}"
        )
        print(
            f"      Singles (n={len(dstr)}): max={st['single_max_pr']*100:5.1f}%, mean={st['single_mean_pr']*100:5.1f}%, "
            f"std={st['single_std_pr']*100:4.1f}%, min={st['single_min_pr']*100:5.1f}%, "
            f"max_lo={st['single_max_lo']}, max_run={st['single_max_run']}, >base={st['single_improve_cnt']}"
        )
        top_s_txt = ", ".join(f"i={t[4]}({t[0]*100:.1f}%,lo={t[1]},run={t[2]})" for t in st["top_singles"][:5])
        print(f"      Top singles: {top_s_txt}")
        print(
            f"      Pairs (C({len(dstr)},2)={len(dstr)*(len(dstr)-1)//2}): max={st['pair_max_pr']*100:5.1f}%, "
            f"mean={st['pair_mean_pr']*100:5.1f}%, std={st['pair_std_pr']*100:4.1f}%, "
            f"max_lo={st['pair_max_lo']}, max_run={st['pair_max_run']}, >base={st['pair_improve_cnt']}"
        )
        top_p_txt = ", ".join(f"({t[4]},{t[5]}):{t[0]*100:.1f}%(lo={t[1]},run={t[2]})" for t in st["top_pairs"][:5])
        print(f"      Top pairs:   {top_p_txt}")

    # --- 3.C: 2-Adic Hensel Lifting y Reduccion Reticular LLL ---
    print("\n  [3.C] 2-Adic Hensel Lifting (10^m == 0 mod 2^m) y Reduccion Reticular LLL:")
    hensel_specs = [
        ("dbbi91(1..9,L=38,AZ)", dbbi_19, 38, 9, AZ_SET, "AZ"),
        ("dbbi91(1..9,L=37,AZ)", dbbi_19, 37, 9, AZ_SET, "AZ"),
        ("dbbi91(0..8,L=37,AZ)", dbbi_08, 37, 9, AZ_SET, "AZ"),
        ("dbbi91(1..9,L=38,PR)", dbbi_19, 38, 5, PRINT_SET, "PR"),
        ("clean70(1..9,L=29,AZ)", c70_19, 29, 9, AZ_SET, "AZ"),
        ("clean70(0..8,L=29,AZ)", c70_08, 29, 9, AZ_SET, "AZ"),
        ("clean70(1..9,L=29,PR)", c70_19, 29, 5, PRINT_SET, "PR"),
        ("tok63(sum19,L=26,AZ)", tok63_digits, 26, 9, AZ_SET, "AZ"),
    ]
    for hname, dstr, tL, mw, vset, vtag in hensel_specs:
        t_h0 = time.time()
        nodes_d, sols_d, best_d = hensel_2adic_dfs(dstr, tL, mw, vset)
        dt_d = time.time() - t_h0
        beam_n, sols_b, best_b = hensel_2adic_beam(dstr, tL, vset, beam_width=500)
        print(
            f"    [Hensel {hname:22s}] DFS(w<={mw}): nodes={nodes_d:6d} ({dt_d:.2f}s) sols={len(sols_d)} "
            f"max_lsb={best_d[0]}/{tL} (w={len(best_d[1])}); Beam(w=inf): sols={len(sols_b)} "
            f"max_lsb={best_b[0]}/{tL} (w={len(best_b[1])}) tail={best_b[2][-10:]!r}"
        )
        for ch, bs in sols_d + sols_b:
            register_candidate(f"3C:hensel:{hname}:w{len(ch)}", bs, str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=True)
        if best_d[2]:
            register_candidate(f"3C:hensel_best:{hname}", best_d[2], str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=True)
        if best_b[2]:
            register_candidate(f"3C:beam_best:{hname}", best_b[2], str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=True)

    lll_specs = [
        ("dbbi91(1..9,L=38,0x6c)", dbbi_19, 38, 0x6C, 3, 4),
        ("dbbi91(1..9,L=37,0x6c)", dbbi_19, 37, 0x6C, 3, 4),
        ("dbbi91(0..8,L=37,0x6c)", dbbi_08, 37, 0x6C, 3, 4),
        ("clean70(1..9,L=29,0x6c)", c70_19, 29, 0x6C, 99, 100),
        ("clean70(0..8,L=29,0x6c)", c70_08, 29, 0x6C, 99, 100),
        ("tok63(sum19,L=26,0x6c)", tok63_digits, 26, 0x6C, 99, 100),
    ]
    for lname, dstr, tL, cbyte, dn, dd in lll_specs:
        t_l0 = time.time()
        res_l = solve_lll_zero_detector(dstr, tL, center_byte=cbyte, delta_num=dn, delta_den=dd)
        dt_l = time.time() - t_l0
        if res_l:
            best_l = max(res_l, key=lambda r: (r["is_bin"], r["lo"], r["pr"], r["run"]))
            print(
                f"    [LLL {lname:24s}] {dt_l:.2f}s | rows(t=1)={len(res_l)} | best: bin={best_l['is_bin']} "
                f"nz={best_l['nz_all']} max|x|={best_l['max_abs_x']} max|e|={best_l['max_abs_e']} "
                f"clipped pr={best_l['pr']}/{best_l['len']} lo={best_l['lo']} run={best_l['run']} -> {best_l['bytes'][:36]!r}"
            )
            for rl in res_l:
                register_candidate(
                    f"3C:lll:{lname}:r{rl['row']}", rl["bytes"], str_cands, byte_cands, primary_cands, secp_hits, keep_bytes=True
                )
        else:
            print(f"    [LLL {lname:24s}] {dt_l:.2f}s | rows(t=1)=0")


def section4_oracle(
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
) -> tuple[int, int, int, int, float]:
    """[4] Evaluacion criptografica en Oraculo AES (gsmg_oracle.py) y SECP256K1."""
    print("\n" + "=" * 92)
    print("=== [4] VERIFICACION CRIPTOGRAFICA EN ORACULO AES (gsmg_oracle.py) Y SECP256K1 ===")
    print("=" * 92)

    pws: set[bytes] = set()
    for b in sorted(byte_cands):
        if 1 <= len(b) <= 220:
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    for s in sorted(str_cands):
        if 1 <= len(s) <= 220:
            b = s.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    for s in sorted(primary_cands):
        if not s or len(s) > 160:
            continue
        b = s.encode("utf-8", errors="ignore")
        pws.add(hashlib.md5(b).hexdigest().encode("ascii"))
        for comb in (
            f"479484{s}ciaobellao",
            f"479484{s}ciaobellao8686",
            f"{LASTWORDS}{s}",
            f"{s}{LASTWORDS}",
        ):
            cb = comb.encode("utf-8", errors="ignore")
            pws.add(cb)
            pws.add(hashlib.sha256(cb).hexdigest().encode("ascii"))

    pw_list = sorted(pws)
    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]
    print(f"  Strings unicos: {len(str_cands)} | Bytes unicos: {len(byte_cands)} | Primary: {len(primary_cands)}")
    print(f"  Passphrases unicas en oraculo: {len(pw_list)}")
    print(f"  Evaluaciones AES totales: {len(pw_list) * len(cts) * 2} (3 CTs x 2 KDFs sha256/md5)")

    hits = 0
    t_eval0 = time.time()
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:64]} -> {res}")
    dt_eval = time.time() - t_eval0
    print(f"  Oraculo completado en {dt_eval:.2f}s | AES Hits={hits} | SECP256K1 Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), len(pw_list) * len(cts) * 2, hits, len(secp_hits), dt_eval


def main() -> None:
    t0 = time.time()
    soup = load_soup()
    dbbi = soup["dbbi"]
    rows = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    clean70_canon, _ = extract_clean70(
        rows, [(4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 11), (4, 6, 11)]
    )
    clean70_c4610, _ = extract_clean70(rows, [(4, 6, 10)] * 7)

    section0_controls(soup)

    str_cands: set[str] = set()
    byte_cands: set[bytes] = set()
    primary_cands: set[str] = set()
    secp_hits: list[tuple[str, str, str]] = []

    section1_matrixsumlist_procedure(soup, clean70_canon, clean70_c4610, str_cands, byte_cands, primary_cands, secp_hits)
    section2_truncation_slices(soup, clean70_canon, clean70_c4610, str_cands, byte_cands, primary_cands, secp_hits)
    section3_zero_injection_hensel_lll(soup, clean70_canon, clean70_c4610, str_cands, byte_cands, primary_cands, secp_hits)
    n_pws, n_evals, hits, n_secp, dt_eval = section4_oracle(str_cands, byte_cands, primary_cands, secp_hits)

    print("\n" + "=" * 92)
    print(
        f"EXP 586 FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} "
        f"| Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={n_secp}"
    )
    print("=" * 92)


if __name__ == "__main__":
    main()
