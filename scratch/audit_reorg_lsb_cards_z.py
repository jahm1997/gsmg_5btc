#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Auditoria exhaustiva de reorganizacion previa a la decodificacion:
1A) dbbi (7 filas x 13 chars = 7! = 5.040 permutaciones x 4 lecturas x 3 mapas decimales)
    con poda LSB exacta (10^8 == 0 mod 2^8, 10^16 == 0 mod 2^16) y evaluacion en gsmg_oracle.
1B) faed en cuadros (6x95 = 720, 6x91+cola = 1.440, dbbi+6x91 = 5.040 permutaciones)
    para restauracion LSB Base-10 / Base-9, hex(sha256) y XOR/suma por bloque en gsmg_oracle.
2)  Reorganizacion de los 5 segmentos 'z' de la sopa (5! = 120) y de las 8 tarjetas de
    theseedisplanted.html por color (864) acoplados con thispassword, enter, matrixsumlist
    y lastwordsbeforearchichoice bajo hex(sha256) en gsmg_oracle.
"""

import os
import sys
import json
import time
import math
import base64
import hashlib
import argparse
import itertools
import operator
from functools import reduce
from concurrent.futures import ProcessPoolExecutor

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)
import gsmg_oracle as oracle


ALNUM_SET = set(range(48, 58)) | set(range(97, 123))  # [0-9a-z]
PRINT_SET = set(range(32, 127))  # ASCII imprimible estandar


def is_alnum_bytes(bs: bytes) -> bool:
    return all(b in ALNUM_SET for b in bs)


def is_print_bytes(bs: bytes) -> bool:
    return all(b in PRINT_SET for b in bs)


def make_trans_table(zero_char: str | None = None):
    mapping = {ord(chr(97 + i)): ord(str(i + 1)) for i in range(9)}  # a..i -> 1..9
    mapping[ord("o")] = ord("0")
    if zero_char is not None:
        mapping[ord(zero_char)] = ord("0")
    return mapping


TRANS_SIN0 = make_trans_table(None)
TRANS_B0 = make_trans_table("b")
TRANS_E0 = make_trans_table("e")
TRANS_08 = {ord(chr(97 + i)): ord(str(i)) for i in range(9)}  # a..i -> 0..8


def int_to_big_bytes(n: int) -> bytes:
    if n == 0:
        return b"\x00"
    return n.to_bytes((n.bit_length() + 7) // 8, "big")


def bijective_base9_to_int(s: str) -> int:
    val = 0
    for ch in s:
        val = val * 9 + (ord(ch) - 96)
    return val


def verify_positive_controls():
    """Verifica controles positivos del oraculo, agda/cfob, teorema LSB y candado sintetico."""
    candados = oracle.cargar_4_candados(BASE_DIR)

    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = oracle.evaluar_candidato_aes(ct_p2, pw_p2, md="sha256")
    assert res_p2 and res_p2["valido"] and res_p2["tipo"] == "ASCII_TEXT"

    with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
        ct_p32 = base64.b64decode(b"".join(f.read().split()))
    pw_p32 = hashlib.sha256(
        b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    ).hexdigest().encode("ascii")
    res_p32 = oracle.evaluar_candidato_aes(ct_p32, pw_p32, md="sha256")
    assert res_p32 and res_p32["valido"] and res_p32["tipo"] == "ASCII_TEXT"

    cfob = "cfobfdhgdobdgooiigdocdaoofidh"
    agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
    cfob_d = cfob.translate(TRANS_SIN0)
    agda_d = agda.translate(TRANS_SIN0)
    n_cfob = int(cfob_d)
    n_agda = int(agda_d)
    b_cfob = int_to_big_bytes(n_cfob)
    b_agda = int_to_big_bytes(n_agda)
    assert b_cfob == b"thispassword"
    assert b_agda == b"lastwordsbeforearchichoice"
    assert (int(cfob_d[-8:]) % 256) == (n_cfob % 256) == b_cfob[-1]
    assert (int(cfob_d[-16:]) % 65536).to_bytes(2, "big") == b_cfob[-2:]
    assert (int(agda_d[-8:]) % 256) == (n_agda % 256) == b_agda[-1]
    assert (int(agda_d[-16:]) % 65536).to_bytes(2, "big") == b_agda[-2:]

    salt = b"12345678"
    pw_syn = hashlib.sha256(b"control_positivo_reorg_lsb").hexdigest().encode("ascii")
    k_syn, iv_syn = oracle.openssl_kdf(pw_syn, salt, md="sha256")
    pt_syn = b"CONTROL_POSITIVO_GSMG_REORG_LSB_2026"
    pad_n = 16 - (len(pt_syn) % 16)
    pt_padded = pt_syn + bytes([pad_n]) * pad_n
    enc = Cipher(algorithms.AES(k_syn), modes.CBC(iv_syn), backend=default_backend()).encryptor()
    ct_syn = b"Salted__" + salt + enc.update(pt_padded) + enc.finalize()
    res_syn = oracle.evaluar_candidato_aes(ct_syn, pw_syn, md="sha256")
    assert res_syn and res_syn["valido"] and res_syn["tipo"] == "ASCII_TEXT" and res_syn["pt"] == pt_syn

    print(
        f"[+] Controles positivos OK: phase2(racha={res_p2['racha']}), "
        f"phase32(racha={res_p32['racha']}), cfob/agda LSB, sintetico OK | candados={len(candados)}",
        flush=True,
    )


_WORKER_TARGETS = None


def _init_worker():
    global _WORKER_TARGETS
    sys.path.insert(0, BASE_DIR)
    import gsmg_oracle as w_oracle
    _WORKER_TARGETS = tuple(w_oracle.cargar_4_candados(BASE_DIR).items())


def _eval_oracle_chunk(chunk):
    import gsmg_oracle as w_oracle

    ops = 0
    hits_real = []
    low_ent = 0
    for pw_bytes, tag in chunk:
        for ct_name, ct_raw in _WORKER_TARGETS:
            ops += 1
            res = w_oracle.evaluar_candidato_aes(ct_raw, pw_bytes, md="sha256")
            if res:
                tipo = res.get("tipo", "")
                if tipo in ("SECP256K1_HIT", "ASCII_TEXT", "EBCDIC_CP037_TEXT", "EBCDIC_CP500_TEXT"):
                    hits_real.append((ct_name, tipo, tag, pw_bytes[:64], res.get("racha", 0), res.get("pt", b"")[:80]))
                else:
                    low_ent += 1
    return ops, hits_real, low_ent


def run_oracle_batch(cand_dict: dict[bytes, str], label: str, n_workers: int):
    items = list(cand_dict.items())
    if not items:
        return 0, [], 0
    chunk_size = max(1, min(400, math.ceil(len(items) / n_workers)))
    chunks = [items[i : i + chunk_size] for i in range(0, len(items), chunk_size)]
    t0 = time.time()
    total_ops = 0
    hits = []
    low_ent = 0
    done_cands = 0
    next_report = 2000
    with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_worker) as ex:
        for w_ops, w_hits, w_low in ex.map(_eval_oracle_chunk, chunks):
            total_ops += w_ops
            done_cands += w_ops // 4
            hits.extend(w_hits)
            low_ent += w_low
            if done_cands >= next_report or done_cands == len(items):
                print(
                    f"    [Progreso {label}] {done_cands}/{len(items)} cands ({total_ops} ops) en {time.time() - t0:.1f}s",
                    flush=True,
                )
                while next_report <= done_cands:
                    next_report += 2000
    dt = time.time() - t0
    print(
        f"  [Oraculo {label}] candidatos_unicos={len(items)} | ops={total_ops} | "
        f"tiempo={dt:.2f}s | hits_reales={len(hits)} | baja_entropia={low_ent}",
        flush=True,
    )
    for h in hits:
        print("    !!! HIT REAL:", h, flush=True)
    return total_ops, hits, low_ent


def analyze_lsb_and_bytes(digit_str: str, stats: dict) -> tuple[bytes, bool, bool, int]:
    """Calcula poda LSB 1/2 bytes y extremos iniciales/finales sobre entero decimal."""
    n = int(digit_str)
    lsb1 = n & 0xFF
    lsb2_hi = (n >> 8) & 0xFF

    l1_alnum = lsb1 in ALNUM_SET
    l2_alnum = l1_alnum and (lsb2_hi in ALNUM_SET)
    l2_print = (lsb1 in PRINT_SET) and (lsb2_hi in PRINT_SET)

    b = int_to_big_bytes(n)
    f2 = b[:2] if len(b) >= 2 else b
    both_alnum = l2_alnum and is_alnum_bytes(f2)
    both_print = l2_print and is_print_bytes(f2)
    full_alnum = is_alnum_bytes(b)
    full_print = is_print_bytes(b)
    racha = oracle.racha_imprimible(b)

    if l1_alnum:
        stats["lsb1_alnum"] += 1
    if l2_alnum:
        stats["lsb2_alnum"] += 1
    if l2_print:
        stats["lsb2_print"] += 1
    if both_alnum:
        stats["both_alnum"] += 1
    if both_print:
        stats["both_print"] += 1
    if full_alnum:
        stats["full_alnum"] += 1
    if full_print:
        stats["full_print"] += 1
    if racha > stats["max_racha"]:
        stats["max_racha"] = racha
    return b, both_alnum, both_print, racha


def task1a_dbbi(dbbi: str, oracle_cands: dict[bytes, str]):
    print("\n" + "=" * 78)
    print("TAREA 1A: DBBI (7 FILAS x 13 CHARS, 5.040 PERMUTACIONES, PODA LSB)")
    print("=" * 78, flush=True)
    assert len(dbbi) == 91
    rows = [dbbi[13 * r : 13 * (r + 1)] for r in range(7)]
    perms = list(itertools.permutations(range(7)))  # 5.040
    maps = [("sin_0", TRANS_SIN0), ("b->0", TRANS_B0), ("e->0", TRANS_E0)]
    readings = ("dir_filas", "rev_filas", "transp", "transp_revcol")

    total_stats = {
        "evals": 0,
        "lsb1_alnum": 0,
        "lsb2_alnum": 0,
        "lsb2_print": 0,
        "both_alnum": 0,
        "both_print": 0,
        "full_alnum": 0,
        "full_print": 0,
        "max_racha": 0,
    }
    best_racha_samples = []

    for r_name in readings:
        for m_name, m_tab in maps:
            st = {k: 0 for k in total_stats}
            for idx_p, p in enumerate(perms):
                if r_name == "dir_filas":
                    s = "".join(rows[i] for i in p)
                elif r_name == "rev_filas":
                    s = "".join(rows[i][::-1] for i in p)
                elif r_name == "transp":
                    s = "".join(rows[i][c] for c in range(13) for i in p)
                else:
                    s = "".join(rows[i][c] for c in range(12, -1, -1) for i in p)

                st["evals"] += 1
                d_str = s.translate(m_tab)
                b, is_both_alnum, is_both_print, r = analyze_lsb_and_bytes(d_str, st)

                if r >= 7:
                    best_racha_samples.append((r, r_name, m_name, p, b, s, d_str))

                # Digests de las 5.040 permutaciones directas de filas
                if m_name == "sin_0" and r_name == "dir_filas":
                    oracle_cands.setdefault(
                        hashlib.sha256(s.encode("ascii")).hexdigest().encode("ascii"),
                        f"dbbi_dir_letters_p{idx_p}",
                    )
                    if is_both_print:
                        oracle_cands.setdefault(b, f"dbbi_dir_bothpr_raw_p{idx_p}")
                        oracle_cands.setdefault(
                            hashlib.sha256(b).hexdigest().encode("ascii"),
                            f"dbbi_dir_bothpr_sha_p{idx_p}",
                        )

                # Todos los sobrevivientes exactos both_alnum en cualquiera de las 4 lecturas x 3 mapas
                if is_both_alnum:
                    oracle_cands.setdefault(b, f"dbbi_an_raw_{r_name}_{m_name}_p{idx_p}")
                    oracle_cands.setdefault(
                        hashlib.sha256(b).hexdigest().encode("ascii"),
                        f"dbbi_an_sha_{r_name}_{m_name}_p{idx_p}",
                    )
                    oracle_cands.setdefault(
                        b.hex().encode("ascii"),
                        f"dbbi_an_hex_{r_name}_{m_name}_p{idx_p}",
                    )
                    oracle_cands.setdefault(
                        hashlib.sha256(s.encode("ascii")).hexdigest().encode("ascii"),
                        f"dbbi_an_letsha_{r_name}_{m_name}_p{idx_p}",
                    )
                    oracle_cands.setdefault(
                        hashlib.sha256(d_str.encode("ascii")).hexdigest().encode("ascii"),
                        f"dbbi_an_digsha_{r_name}_{m_name}_p{idx_p}",
                    )

            for k in total_stats:
                if k == "max_racha":
                    total_stats[k] = max(total_stats[k], st[k])
                else:
                    total_stats[k] += st[k]
            print(
                f"  {r_name:13s} | {m_name:5s} | lsb1_an={st['lsb1_alnum']:4d} "
                f"lsb2_an={st['lsb2_alnum']:3d} both_an={st['both_alnum']:2d} "
                f"both_pr={st['both_print']:3d} full_pr={st['full_print']} max_racha={st['max_racha']}",
                flush=True,
            )

    best_racha_samples.sort(key=lambda x: -x[0])
    for r, rn, mn, p, b, s, d_str in best_racha_samples[:60]:
        oracle_cands.setdefault(b, f"dbbi_topr_{r}_{rn}_{mn}")
        oracle_cands.setdefault(hashlib.sha256(b).hexdigest().encode("ascii"), f"dbbi_topr_sha_{r}_{rn}_{mn}")

    print(
        f"  [Resumen dbbi] evals={total_stats['evals']} | lsb1_an={total_stats['lsb1_alnum']} | "
        f"lsb2_an={total_stats['lsb2_alnum']} | both_an={total_stats['both_alnum']} | "
        f"both_pr={total_stats['both_print']} | full_pr={total_stats['full_print']} | "
        f"max_racha={total_stats['max_racha']}",
        flush=True,
    )
    return total_stats


def eval_faed_block_family(
    name: str,
    blocks: list[str],
    tail_variants: list[tuple[str, str, str]],
    oracle_cands: dict[bytes, str],
    include_chain_all: bool,
):
    k = len(blocks)
    perms = list(itertools.permutations(range(k)))
    st_b10 = {k_: 0 for k_ in ("evals", "lsb1_alnum", "lsb2_alnum", "lsb2_print", "both_alnum", "both_print", "full_alnum", "full_print", "max_racha")}
    st_b9 = {k_: 0 for k_ in ("evals", "lsb1_alnum", "lsb2_alnum", "lsb2_print", "both_alnum", "both_print", "full_alnum", "full_print", "max_racha")}

    # Reducciones por bloque invariantes al orden (XOR y suma)
    blen = len(blocks[0])
    if all(len(blk) == blen for blk in blocks):
        xor_ord = bytes([reduce(operator.xor, (ord(blk[i]) for blk in blocks)) for i in range(blen)])
        sum_ord_mod256 = bytes([sum(ord(blk[i]) for blk in blocks) % 256 for i in range(blen)])
        sum_1_9_str = "".join(str(sum(ord(blk[i]) - 96 for blk in blocks)) for i in range(blen))
        sum_0_8_mod9 = "".join(str(sum(ord(blk[i]) - 97 for blk in blocks) % 9) for i in range(blen))
        xor_0_8 = "".join(str(reduce(operator.xor, (ord(blk[i]) - 97 for blk in blocks))) for i in range(blen))

        sha_digs = [hashlib.sha256(blk.encode("ascii")).digest() for blk in blocks]
        xor_sha = bytearray(32)
        for d in sha_digs:
            for j in range(32):
                xor_sha[j] ^= d[j]
        xor_sha_b = bytes(xor_sha)

        ints_10 = [int(blk.translate(TRANS_SIN0)) for blk in blocks]
        ints_9 = [int(blk.translate(TRANS_08), 9) for blk in blocks]
        sum_i10 = sum(ints_10)
        xor_i10 = reduce(operator.xor, ints_10)
        sum_i9 = sum(ints_9)
        xor_i9 = reduce(operator.xor, ints_9)

        for tag_red, val_b in [
            ("xor_ord", xor_ord),
            ("sum_ord_mod256", sum_ord_mod256),
            ("sum_1_9_str", sum_1_9_str.encode("ascii")),
            ("sum_0_8_mod9", sum_0_8_mod9.encode("ascii")),
            ("xor_0_8", xor_0_8.encode("ascii")),
            ("xor_sha_raw", xor_sha_b),
            ("xor_sha_hex", xor_sha_b.hex().encode("ascii")),
            ("sum_int10_bytes", int_to_big_bytes(sum_i10)),
            ("xor_int10_bytes", int_to_big_bytes(xor_i10)),
            ("sum_int9_bytes", int_to_big_bytes(sum_i9)),
            ("xor_int9_bytes", int_to_big_bytes(xor_i9)),
        ]:
            oracle_cands.setdefault(val_b, f"{name}_{tag_red}_raw")
            oracle_cands.setdefault(
                hashlib.sha256(val_b).hexdigest().encode("ascii"),
                f"{name}_{tag_red}_sha",
            )

    for v_tag, pre, suf in tail_variants:
        for idx_p, p in enumerate(perms):
            seq_blocks = [blocks[i] for i in p]
            s = pre + "".join(seq_blocks) + suf

            # Base-10 (sin_0)
            d10 = s.translate(TRANS_SIN0)
            st_b10["evals"] += 1
            b10, b10_both_an, b10_both_pr, _ = analyze_lsb_and_bytes(d10, st_b10)

            # Base-9 (0..8 y biyectiva 1..9)
            d9 = s.translate(TRANS_08)
            n9 = int(d9, 9)
            b9 = int_to_big_bytes(n9)
            n9_bij = bijective_base9_to_int(s)
            b9_bij = int_to_big_bytes(n9_bij)

            b9_lsb2_an = False
            for nb, bb in ((n9, b9), (n9_bij, b9_bij)):
                st_b9["evals"] += 1
                l1 = nb & 0xFF
                l2h = (nb >> 8) & 0xFF
                if l1 in ALNUM_SET:
                    st_b9["lsb1_alnum"] += 1
                if (l1 in ALNUM_SET) and (l2h in ALNUM_SET):
                    st_b9["lsb2_alnum"] += 1
                    b9_lsb2_an = True
                if (l1 in PRINT_SET) and (l2h in PRINT_SET):
                    st_b9["lsb2_print"] += 1
                f2 = bb[:2] if len(bb) >= 2 else bb
                if (l1 in ALNUM_SET) and (l2h in ALNUM_SET) and is_alnum_bytes(f2):
                    st_b9["both_alnum"] += 1
                if (l1 in PRINT_SET) and (l2h in PRINT_SET) and is_print_bytes(f2):
                    st_b9["both_print"] += 1
                if is_alnum_bytes(bb):
                    st_b9["full_alnum"] += 1
                if is_print_bytes(bb):
                    st_b9["full_print"] += 1
                r9 = oracle.racha_imprimible(bb)
                if r9 > st_b9["max_racha"]:
                    st_b9["max_racha"] = r9

            # hex(sha256(letras)) para todas las permutaciones
            oracle_cands.setdefault(
                hashlib.sha256(s.encode("ascii")).hexdigest().encode("ascii"),
                f"{name}{v_tag}_letters_sha_p{idx_p}",
            )
            if include_chain_all:
                h_chain = b""
                for blk in seq_blocks:
                    h_chain = hashlib.sha256(h_chain + blk.encode("ascii")).digest()
                oracle_cands.setdefault(
                    h_chain.hex().encode("ascii"),
                    f"{name}{v_tag}_chain_sha_p{idx_p}",
                )

            if b10_both_an or b10_both_pr:
                oracle_cands.setdefault(b10, f"{name}{v_tag}_b10_raw_p{idx_p}")
                oracle_cands.setdefault(
                    hashlib.sha256(b10).hexdigest().encode("ascii"),
                    f"{name}{v_tag}_b10_sha_p{idx_p}",
                )
            if b9_lsb2_an:
                for tag9, bb in (("b9_08", b9), ("b9_bij", b9_bij)):
                    if len(bb) >= 2 and bb[-1] in ALNUM_SET and bb[-2] in ALNUM_SET:
                        oracle_cands.setdefault(bb, f"{name}{v_tag}_{tag9}_raw_p{idx_p}")
                        oracle_cands.setdefault(
                            hashlib.sha256(bb).hexdigest().encode("ascii"),
                            f"{name}{v_tag}_{tag9}_sha_p{idx_p}",
                        )

    print(
        f"  [{name}] perms={len(perms)*len(tail_variants)} | "
        f"B10: lsb1_an={st_b10['lsb1_alnum']} lsb2_an={st_b10['lsb2_alnum']} "
        f"both_an={st_b10['both_alnum']} both_pr={st_b10['both_print']} "
        f"full_pr={st_b10['full_print']} max_racha={st_b10['max_racha']} | "
        f"B9: lsb1_an={st_b9['lsb1_alnum']} lsb2_an={st_b9['lsb2_alnum']} "
        f"both_an={st_b9['both_alnum']} full_pr={st_b9['full_print']} max_racha={st_b9['max_racha']}",
        flush=True,
    )
    return st_b10, st_b9


def task1b_faed(dbbi: str, faed: str, oracle_cands: dict[bytes, str]):
    print("\n" + "=" * 78)
    print("TAREA 1B: FAED EN CUADROS (6x95=720, 6x91+COLA=1.440, DBBI+6x91=5.040)")
    print("=" * 78, flush=True)
    assert len(faed) == 570
    b6_95 = [faed[95 * i : 95 * (i + 1)] for i in range(6)]
    b6_91 = [faed[91 * i : 91 * (i + 1)] for i in range(6)]
    tail24 = faed[546:570]
    assert len(tail24) == 24

    r1 = eval_faed_block_family("faed_6x95", b6_95, [("", "", "")], oracle_cands, include_chain_all=True)
    r2 = eval_faed_block_family(
        "faed_6x91_tail",
        b6_91,
        [("_delante", tail24, ""), ("_detras", "", tail24)],
        oracle_cands,
        include_chain_all=False,
    )
    r3 = eval_faed_block_family(
        "dbbi_faed_7x91",
        [dbbi] + b6_91,
        [("", "", "")],
        oracle_cands,
        include_chain_all=False,
    )
    return r1, r2, r3


def task2_cards_and_z_segments(oracle_cands: dict[bytes, str]):
    print("\n" + "=" * 78)
    print("TAREA 2: 5 SEGMENTOS 'z' DE LA SOPA Y 8 TARJETAS DE THESEEDISPLANTED.HTML")
    print("=" * 78, flush=True)
    with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
        sopa_raw = f.read().strip()
    z_segs = sopa_raw.split("z")
    assert len(z_segs) == 5
    print(f"  Segmentos 'z' longitudes: {[len(x) for x in z_segs]}", flush=True)

    anchors = ["thispassword", "enter", "matrixsumlist", "lastwordsbeforearchichoice"]
    anchor_vals = ["thispassword", "enter", "6108766549978798108108736759668", "ciaobellao"]
    anchor_perms_names = list(itertools.permutations(anchors))  # 24
    # Subconjunto canonico de 6 ordenes clave para producto cartesiano masivo
    key_anchor_strings = [
        "thispasswordentermatrixsumlistlastwordsbeforearchichoice",
        "matrixsumlistlastwordsbeforearchichoicethispasswordenter",
        "thispasswordmatrixsumlistlastwordsbeforearchichoiceenter",
        "6108766549978798108108736759668ciaobellaothispasswordenter",
        "thispasswordenter6108766549978798108108736759668ciaobellao",
    ]

    z_decoded_v1 = [z_segs[0], "lastwordsbeforearchichoice", "thispassword", z_segs[3], z_segs[4]]
    z_decoded_v2 = [z_segs[0], "ciaobellao", "thispassword", z_segs[3], z_segs[4]]
    z_before = len(oracle_cands)

    for z_idx, z_pool in enumerate((z_segs, z_decoded_v1, z_decoded_v2)):
        for p in itertools.permutations(range(5)):
            for sep in ("", "z", " ", "\n"):
                s_z = sep.join(z_pool[i] for i in p)
                oracle_cands.setdefault(
                    hashlib.sha256(s_z.encode("utf-8")).hexdigest().encode("ascii"),
                    f"zseg_v{z_idx}",
                )
            if z_idx == 0:
                s_base = "".join(z_pool[i] for i in p)
                for a_str in key_anchor_strings:
                    oracle_cands.setdefault(
                        hashlib.sha256((s_base + a_str).encode("utf-8")).hexdigest().encode("ascii"),
                        "zseg_pre_key",
                    )
                    oracle_cands.setdefault(
                        hashlib.sha256((a_str + s_base).encode("utf-8")).hexdigest().encode("ascii"),
                        "zseg_post_key",
                    )

    print(f"  Candidatos unicos agregados por 5 segmentos 'z': {len(oracle_cands) - z_before}", flush=True)

    cards_frag_sp = ["war", "ca", "dig i", "lo", "gic", "n you", "n ing", "t"]
    cards_frag_ns = ["war", "ca", "digi", "lo", "gic", "nyou", "ning", "t"]
    cards_names = [
        "black_banking - war",
        "blue_ca",
        "blue_dig_i",
        "blue_lock_lo",
        "red_crypto_gic",
        "red_n_you",
        "red_open_lock_n_ing",
        "red_t",
    ]
    cards_color_groups = {"black": [0], "blue": [1, 2, 3], "red": [4, 5, 6, 7]}

    color_orders = []
    for c_ord in itertools.permutations(["black", "blue", "red"]):
        for p0 in itertools.permutations(cards_color_groups[c_ord[0]]):
            for p1 in itertools.permutations(cards_color_groups[c_ord[1]]):
                for p2 in itertools.permutations(cards_color_groups[c_ord[2]]):
                    color_orders.append(p0 + p1 + p2)
    assert len(color_orders) == 864

    c_before = len(oracle_cands)
    for rep_name, arr in (("frag_sp", cards_frag_sp), ("frag_ns", cards_frag_ns), ("names", cards_names)):
        for ord_idx in color_orders:
            for sep in ("", " "):
                card_str = sep.join(arr[i] for i in ord_idx)
                oracle_cands.setdefault(
                    hashlib.sha256(card_str.encode("utf-8")).hexdigest().encode("ascii"),
                    f"cards_color_{rep_name}",
                )
            card_ns = "".join(arr[i] for i in ord_idx)
            for a_str in key_anchor_strings:
                oracle_cands.setdefault(
                    hashlib.sha256((card_ns + a_str).encode("utf-8")).hexdigest().encode("ascii"),
                    f"cards_color_{rep_name}_pre",
                )
                if rep_name == "frag_ns":
                    oracle_cands.setdefault(
                        hashlib.sha256((a_str + card_ns).encode("utf-8")).hexdigest().encode("ascii"),
                        "cards_color_frag_ns_post",
                    )

    # Pares resueltos de tarjetas (warning, logic, canyou, digit: 4! = 24) x todas las 24 perms de anclajes
    paired_cards = ["warning", "logic", "canyou", "digit"]
    for p4 in itertools.permutations(paired_cards):
        s_p4 = "".join(p4)
        oracle_cands.setdefault(
            hashlib.sha256(s_p4.encode("utf-8")).hexdigest().encode("ascii"),
            "cards_paired_4fact",
        )
        for ap in anchor_perms_names:
            a_str = "".join(ap)
            oracle_cands.setdefault(
                hashlib.sha256((s_p4 + a_str).encode("utf-8")).hexdigest().encode("ascii"),
                "cards_paired_pre",
            )
            oracle_cands.setdefault(
                hashlib.sha256((a_str + s_p4).encode("utf-8")).hexdigest().encode("ascii"),
                "cards_paired_post",
            )

    print(f"  Candidatos unicos agregados por 8 tarjetas: {len(oracle_cands) - c_before}", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--part", choices=["1", "2", "all"], default="all")
    args = parser.parse_args()

    t_start = time.time()
    verify_positive_controls()

    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    dbbi = bloques["dbbi"]
    faed = bloques["faed"]

    n_workers = min(8, os.cpu_count() or 4)
    print(f"[+] Workers configurados: {n_workers} | modo={args.part}", flush=True)

    ops1, hits1, low1 = 0, [], 0
    ops2, hits2, low2 = 0, [], 0
    n_c1, n_c2 = 0, 0

    if args.part in ("1", "all"):
        cands_t1: dict[bytes, str] = {}
        task1a_dbbi(dbbi, cands_t1)
        task1b_faed(dbbi, faed, cands_t1)
        n_c1 = len(cands_t1)
        ops1, hits1, low1 = run_oracle_batch(cands_t1, "TAREA_1_DBBI_FAED", n_workers)

    if args.part in ("2", "all"):
        cands_t2: dict[bytes, str] = {}
        task2_cards_and_z_segments(cands_t2)
        n_c2 = len(cands_t2)
        ops2, hits2, low2 = run_oracle_batch(cands_t2, "TAREA_2_Z_TARJETAS", n_workers)

    print("\n" + "=" * 78)
    print("RESUMEN GLOBAL")
    print("=" * 78)
    print(f"  Tarea 1 (dbbi+faed): passphrases={n_c1} | ops_oraculo={ops1} | hits={len(hits1)} | baja_ent={low1}")
    print(f"  Tarea 2 (z+tarjetas): passphrases={n_c2} | ops_oraculo={ops2} | hits={len(hits2)} | baja_ent={low2}")
    print(f"  Total ops_oraculo={ops1 + ops2} | Total hits={len(hits1) + len(hits2)} | Tiempo total={time.time() - t_start:.2f}s", flush=True)


if __name__ == "__main__":
    main()
