#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 634 — Barrido exhaustivo de las 7^7 = 823.543 alineaciones (84 + 7 = 91) en dbbi,
des-clave por fila usando el single alineado (correccion de EXP 507), acoplamiento
7 singles + eichia = 13 con matrixsumlist, y evaluacion en gsmg_oracle.py.
"""

from __future__ import annotations

import base64
import collections
import hashlib
import itertools
import sys
import time
from pathlib import Path
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402


def load_dbbi_rows() -> list[str]:
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    dbbi = sopa[0:91]
    return [dbbi[r * 13:(r + 1) * 13] for r in range(7)]


def run_positive_controls() -> None:
    for fname, pw, exp_r in (
        ("ct_phase2.txt", "causality", 648),
        ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple", 447),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = hashlib.sha256(pw.encode()).hexdigest().encode("ascii")
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r, f"FAIL {fname}: {res}"
        print(f"  [PASS] {fname}: {res['tipo']} racha={res['racha']}")


def row_alignment(row: str, s_r: int) -> tuple[list[str], str]:
    """s_r in 0..6 -> single en 2*s_r; s_r pares a izq, 6-s_r pares desplazados +1 a der."""
    pairs = []
    for k in range(s_r):
        pairs.append(row[2 * k:2 * k + 2])
    single = row[2 * s_r]
    for k in range(s_r, 6):
        pairs.append(row[2 * k + 1:2 * k + 3])
    return pairs, single


def pair_to_id(p: str) -> int:
    return (ord(p[0]) - ord("a")) * 9 + (ord(p[1]) - ord("a"))


def id_to_pair(pid: int) -> str:
    return chr(ord("a") + pid // 9) + chr(ord("a") + pid % 9)


def exhaustive_7pow7_search(rows: list[str]) -> dict:
    # Precomputar las 7x7 variantes de fila
    row_pairs = np.zeros((7, 7, 6), dtype=np.int32)
    row_first = np.zeros((7, 7, 6), dtype=np.int32)
    row_singles = [[""] * 7 for _ in range(7)]

    for r in range(7):
        for s in range(7):
            prs, sg = row_alignment(rows[r], s)
            row_singles[r][s] = sg
            for c, p in enumerate(prs):
                row_pairs[r, s, c] = pair_to_id(p)
                row_first[r, s, c] = ord(p[0]) - ord("a")

    # Generar todas las 7^5 = 16.807 combinaciones para las filas 2..6
    tail_tuples = np.array(list(itertools.product(range(7), repeat=5)), dtype=np.int32)  # (16807, 5)
    n_batch = tail_tuples.shape[0]
    row_idx = np.arange(n_batch)

    top_A = []  # (U, -IC, tuple)
    top_B = []  # (-IC, U, tuple)
    top_C = []  # (-(b_star), -(bebf), -IC, tuple)
    top_D = []  # (-vert_homog, -IC, tuple)

    # Precomputar bloques de pares para filas 2..6 (16807, 30)
    tail_p26 = np.concatenate([row_pairs[r, tail_tuples[:, r - 2], :] for r in range(2, 7)], axis=1)
    tail_f26 = np.concatenate([row_first[r, tail_tuples[:, r - 2], :] for r in range(2, 7)], axis=1)

    for s0 in range(7):
        p0 = np.broadcast_to(row_pairs[0, s0], (n_batch, 6))
        f0 = np.broadcast_to(row_first[0, s0], (n_batch, 6))
        for s1 in range(7):
            p1 = np.broadcast_to(row_pairs[1, s1], (n_batch, 6))
            f1 = np.broadcast_to(row_first[1, s1], (n_batch, 6))

            batch_pairs = np.concatenate([p0, p1, tail_p26], axis=1)  # (16807, 42)
            batch_first = np.concatenate([f0, f1, tail_f26], axis=1)  # (16807, 42)

            # Histograma 81 pares por fila
            hist = np.zeros((n_batch, 81), dtype=np.int16)
            for col in range(42):
                hist[row_idx, batch_pairs[:, col]] += 1

            U = np.sum(hist > 0, axis=1)
            ic42 = np.sum(hist * (hist - 1), axis=1).astype(np.float64) / (42 * 41)
            b_star = np.sum(hist[:, 9:18], axis=1)
            bebf = hist[:, 13] + hist[:, 14]

            # Criterio D: homogeneidad vertical de primer caracter en cada una de las 6 columnas P0..P5
            # Sumamos la frecuencia maxima de letra inicial en cada columna P0..P5 (max teorico 42)
            vert_score = np.zeros(n_batch, dtype=np.int32)
            for c_p in range(6):
                col_f = batch_first[:, c_p::6]  # (16807, 7)
                chist = np.zeros((n_batch, 9), dtype=np.int16)
                for r_p in range(7):
                    chist[row_idx, col_f[:, r_p]] += 1
                vert_score += np.max(chist, axis=1)

            # Extraer top locales del batch para no ordenar todo al final
            # A: menor U
            min_u = int(np.min(U))
            idx_a = np.where(U <= min_u + 1)[0]
            for i in idx_a:
                tup = (s0, s1, int(tail_tuples[i, 0]), int(tail_tuples[i, 1]), int(tail_tuples[i, 2]), int(tail_tuples[i, 3]), int(tail_tuples[i, 4]))
                top_A.append((int(U[i]), -float(ic42[i]), tup))

            # B: mayor IC
            idx_b = np.argpartition(ic42, -5)[-5:]
            for i in idx_b:
                tup = (s0, s1, int(tail_tuples[i, 0]), int(tail_tuples[i, 1]), int(tail_tuples[i, 2]), int(tail_tuples[i, 3]), int(tail_tuples[i, 4]))
                top_B.append((-float(ic42[i]), int(U[i]), tup))

            # C: mayor b_star y be+bf
            score_c = b_star * 100 + bebf
            idx_c = np.argpartition(score_c, -5)[-5:]
            for i in idx_c:
                tup = (s0, s1, int(tail_tuples[i, 0]), int(tail_tuples[i, 1]), int(tail_tuples[i, 2]), int(tail_tuples[i, 3]), int(tail_tuples[i, 4]))
                top_C.append((-int(b_star[i]), -int(bebf[i]), -float(ic42[i]), int(U[i]), tup))

            # D: mayor vert_score
            idx_d = np.argpartition(vert_score, -5)[-5:]
            for i in idx_d:
                tup = (s0, s1, int(tail_tuples[i, 0]), int(tail_tuples[i, 1]), int(tail_tuples[i, 2]), int(tail_tuples[i, 3]), int(tail_tuples[i, 4]))
                top_D.append((-int(vert_score[i]), -float(ic42[i]), int(U[i]), tup))

    # Deduplicar y ordenar
    def dedup(lst, key_idx):
        seen = set()
        out = []
        for item in sorted(lst):
            t = item[key_idx]
            if t not in seen:
                seen.add(t)
                out.append(item)
            if len(out) >= 5:
                break
        return out

    return {
        "A": dedup(top_A, 2),
        "B": dedup(top_B, 2),
        "C": dedup(top_C, 4),
        "D": dedup(top_D, 3),
    }


def format_alignment_details(rows: list[str], tup: tuple[int, ...]) -> dict:
    mat = []
    singles = []
    for r, s in enumerate(tup):
        prs, sg = row_alignment(rows[r], s)
        mat.append(prs)
        singles.append(sg)
    flat = [p for r in mat for p in r]
    cnt = collections.Counter(flat)
    u = len(cnt)
    ic = sum(v * (v - 1) for v in cnt.values()) / (42 * 41)
    b_star = sum(1 for p in flat if p[0] == "b")
    bebf = sum(1 for p in flat if p in ("be", "bf"))
    return {
        "tup": tup,
        "singles": "".join(singles),
        "mat": mat,
        "flat": flat,
        "U": u,
        "IC": ic,
        "b_star": b_star,
        "bebf": bebf,
    }


def row_key_dekey(rows: list[str], tup: tuple[int, ...]) -> list[tuple[str, float, int, str]]:
    """Fase 2: Des-clave por fila usando su propio single alineado S[r] o s_r."""
    det = format_alignment_details(rows, tup)
    mat = det["mat"]
    singles = det["singles"]
    results = []

    for mode in ("a1..9", "a0..8"):
        offset = 1 if mode == "a1..9" else 0
        for key_src in ("single_val", "s_r", "2s_r"):
            keys = []
            for r in range(7):
                if key_src == "single_val":
                    keys.append(ord(singles[r]) - ord("a") + offset)
                elif key_src == "s_r":
                    keys.append(tup[r])
                else:
                    keys.append(2 * tup[r])

            # 1. Componente a componente mod 9 -> pares a..i
            for sign_name, sign in (("sub", -1), ("add", 1)):
                out_pairs = []
                for r in range(7):
                    k = keys[r]
                    for p in mat[r]:
                        x = (ord(p[0]) - ord("a") + sign * k) % 9
                        y = (ord(p[1]) - ord("a") + sign * k) % 9
                        out_pairs.append(chr(ord("a") + x) + chr(ord("a") + y))
                cnt = collections.Counter(out_pairs)
                ic = sum(v * (v - 1) for v in cnt.values()) / (42 * 41)
                results.append((f"{mode}/{key_src}/comp_{sign_name}_mod9", ic, len(cnt), "".join(out_pairs)))

            # 2. Valor de par (decimal y base9) +- key mod 26 -> A..Z
            for val_name in ("dec", "base9"):
                for sign_name, sign in (("sub", -1), ("add", 1)):
                    chars = []
                    for r in range(7):
                        k = keys[r]
                        for p in mat[r]:
                            x = ord(p[0]) - ord("a") + offset
                            y = ord(p[1]) - ord("a") + offset
                            v = (10 * x + y) if val_name == "dec" else (9 * x + y)
                            c_az = chr(ord("A") + ((v + sign * k) % 26))
                            chars.append(c_az)
                    cnt = collections.Counter(chars)
                    ic = sum(v * (v - 1) for v in cnt.values()) / (42 * 41)
                    results.append((f"{mode}/{key_src}/{val_name}_{sign_name}_mod26", ic, len(cnt), "".join(chars)))

    results.sort(key=lambda x: x[1], reverse=True)
    return results


def main() -> None:
    t0 = time.time()
    print("=== EXP 634: BARRIDO EXHAUSTIVO 7^7 = 823.543 ALINEACIONES DE DBBI + ROW-KEY + EICHIA ===")
    run_positive_controls()

    rows = load_dbbi_rows()
    opt = exhaustive_7pow7_search(rows)
    print(f"\n[Fase 1] Barrido de 823.543 alineaciones completado en {time.time() - t0:.2f}s\n")

    selected_tuples = set()
    for crit, label in [
        ("A", "Criterio A (Minimo vocabulario unico U)"),
        ("B", "Criterio B (Maximo IC_42)"),
        ("C", "Criterio C (Maximo pares b* y be+bf)"),
        ("D", "Criterio D (Maxima homogeneidad vertical P0..P5)"),
    ]:
        print(f"--- {label} ---")
        for item in opt[crit]:
            tup = item[-1]
            selected_tuples.add(tup)
            det = format_alignment_details(rows, tup)
            print(
                f"  tuple={tup} | singles={det['singles']} | U={det['U']} | IC={det['IC']:.5f} | "
                f"b*={det['b_star']} | be+bf={det['bebf']}"
            )
            for ri, prow in enumerate(det["mat"]):
                print(f"    F{ri}: {' '.join(prow)}  [{det['singles'][ri]}]")

    # Anadir las 4 variantes (6,6,6,6,6,{4,5},{4,5})
    for a5 in (4, 5):
        for a6 in (4, 5):
            selected_tuples.add((6, 6, 6, 6, 6, a5, a6))

    print("\n[Fase 2] Des-clave por fila usando su single alineado:")
    best_dekey = []
    dekey_cands: set[str] = set()
    for tup in sorted(selected_tuples):
        res_list = row_key_dekey(rows, tup)
        for name, ic, u, s_out in res_list[:3]:
            best_dekey.append((ic, u, tup, name, s_out))
            dekey_cands.add(s_out)
            dekey_cands.add(s_out.lower())
    best_dekey.sort(reverse=True)
    for ic, u, tup, name, s_out in best_dekey[:10]:
        print(f"  IC={ic:.5f} | U={u:2d} | {tup} | {name:32s} -> {s_out[:60]}")

    # Fase 3: 7 singles + eichia = 13 + matrixsumlist + evaluacion en gsmg_oracle.py
    cands_str: set[str] = set(dekey_cands)
    msl = "matrixsumlist"
    eichia = "eichia"

    for tup in selected_tuples:
        det = format_alignment_details(rows, tup)
        sg = det["singles"]
        pos_str = "".join(str(x) for x in tup)
        pos_2s = "".join(str(2 * x) for x in tup)
        s_84 = "".join(det["flat"])
        cands_str.update([sg, sg.upper(), pos_str, pos_2s, s_84, s_84.upper()])
        cands_str.add("".join(str(ord(c) - ord("a") + 1) for c in sg))
        cands_str.add("".join(str(ord(c) - ord("a")) for c in sg))

        # 7 singles + eichia = 13 chars
        for c13 in (sg + eichia, eichia + sg, sg + eichia[::-1], sg[::-1] + eichia):
            cands_str.add(c13)
            cands_str.add(c13.upper())
            # Sumar / restar mod 26 con matrixsumlist
            s_add = "".join(chr(ord("a") + ((ord(a) - 97 + ord(b) - 97) % 26)) for a, b in zip(c13, msl))
            s_sub = "".join(chr(ord("a") + ((ord(a) - 97 - (ord(b) - 97)) % 26)) for a, b in zip(c13, msl))
            cands_str.update([s_add, s_sub, s_add.upper(), s_sub.upper()])

    # Construir pool AES (raw, sha256, dsha256)
    pool: set[bytes] = set()
    for s in cands_str:
        b = s.encode("utf-8", errors="ignore")
        h1 = hashlib.sha256(b).hexdigest().encode("ascii")
        h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
        pool.update((b, h1, h2))

    targets = gsmg_oracle.cargar_4_candados(BASE_DIR)
    hits = 0
    evals = 0
    for fn, ct in targets.items():
        for pw in pool:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits += 1
                    print(f"  [HIT] {fn} ({md}) pw={pw[:72]!r} -> {res}")

    print(f"\nRESUMEN EXP 634: tuplas_top={len(selected_tuples)} | cands_str={len(cands_str)} | pool_bytes={len(pool)} | evals={evals:,} | hits={hits} | tiempo={time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
