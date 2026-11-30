#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 633 — Auditoría del Eje Central F4 (suma 49=7^2), Triple Palíndromo (C06, C12, Chevron V),
Escaneo Toroidal 7x13, Plegado de Simetría ('zeroed out' natural) y Capas en V.
"""

from __future__ import annotations

import base64
import hashlib
import sys
import time
from pathlib import Path
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402


def load_dbbi_matrix() -> tuple[str, np.ndarray]:
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    dbbi = sopa[0:91]
    mat = np.array([list(dbbi[r * 13:(r + 1) * 13]) for r in range(7)])
    return dbbi, mat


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


def statistical_and_toroidal_audit(mat_chars: np.ndarray, n_sim: int = 100000) -> dict:
    # Convertir a enteros 1..9
    mat_int = np.vectorize(lambda ch: ord(ch) - ord("a") + 1)(mat_chars)
    m_rot = np.roll(mat_int, -1, axis=0)  # [F1, F2, F3, F4, F5, F6, F0]

    # Verificar propiedades exactas observadas en M_rot
    c12 = m_rot[:, 12]
    c06 = m_rot[:, 6]
    chev_cols = [10, 9, 8, 7, 8, 9, 10]
    chev = m_rot[np.arange(7), chev_cols]
    assert np.all(c12 == c12[::-1]), "C12 no es palindromo"
    assert np.all(c06 == c06[::-1]), "C06 no es palindromo"
    assert np.all(chev == chev[::-1]), "Chevron no es palindromo"
    r06_matches = int(np.sum(m_rot[0] == m_rot[6]))
    total_mirror_matches = int(np.sum(m_rot[:3] == m_rot[6:3:-1]))

    # 1. Escaneo Toroidal 7 x 13 = 91 traslaciones
    toroidal_results = []
    for sr in range(7):
        for sc in range(13):
            sh = np.roll(np.roll(mat_int, -sr, axis=0), -sc, axis=1)
            v_sym = int(np.sum(sh[:3] == sh[6:3:-1]))       # max 39
            h_sym = int(np.sum(sh[:, :6] == sh[:, 12:6:-1]))  # max 42
            c_sym = 0                                         # 180 deg centrosymmetry (max 45)
            for r in range(7):
                for c in range(13):
                    if (r, c) < (6 - r, 12 - c) and sh[r, c] == sh[6 - r, 12 - c]:
                        c_sym += 1
            pal_cols = int(np.sum(np.all(sh[:3] == sh[6:3:-1], axis=0)))
            toroidal_results.append((v_sym, h_sym, c_sym, pal_cols, sr, sc))

    # 2. Monte Carlo 100.000 permutaciones globales y 100.000 intra-columna (vectorizado por batches)
    rng = np.random.default_rng(2026)
    flat = mat_int.ravel()

    def eval_mc(intra_col: bool) -> dict:
        batch = 10000
        hits_exact_3pal_5m = 0
        hits_any2cols_chev_5m = 0
        hits_mirror_ge11 = 0
        max_mirror = 0

        for _ in range(n_sim // batch):
            sims = np.empty((batch, 7, 13), dtype=np.int32)
            if not intra_col:
                for b in range(batch):
                    sims[b] = rng.permutation(flat).reshape(7, 13)
            else:
                # Permutar cada columna independientemente
                for b in range(batch):
                    sims[b] = mat_int
                for c in range(13):
                    idx = np.argsort(rng.random((batch, 7)), axis=1)
                    sims[:, :, c] = mat_int[idx, c]

            # Chequear en todas las 7 rotaciones de fila
            found_exact = np.zeros(batch, dtype=bool)
            found_any2 = np.zeros(batch, dtype=bool)
            best_m = np.zeros(batch, dtype=np.int32)

            for sr in range(7):
                sh = np.roll(sims, -sr, axis=1)  # (batch, 7, 13)
                col_pal = np.all(sh[:, :3, :] == sh[:, 6:3:-1, :], axis=1)  # (batch, 13)
                chev_vals = sh[:, np.arange(7), chev_cols]  # (batch, 7)
                chev_pal = np.all(chev_vals[:, :3] == chev_vals[:, 6:3:-1], axis=1)
                r06_m = np.sum(sh[:, 0, :] == sh[:, 6, :], axis=1)
                tot_m = np.sum(sh[:, :3, :] == sh[:, 6:3:-1, :], axis=(1, 2))
                best_m = np.maximum(best_m, tot_m)

                exact_sr = col_pal[:, 6] & col_pal[:, 12] & chev_pal & (r06_m >= 5)
                any2_sr = (np.sum(col_pal, axis=1) >= 2) & chev_pal & (r06_m >= 5)
                found_exact |= exact_sr
                found_any2 |= any2_sr

            hits_exact_3pal_5m += int(np.sum(found_exact))
            hits_any2cols_chev_5m += int(np.sum(found_any2))
            hits_mirror_ge11 += int(np.sum(best_m >= total_mirror_matches))
            max_mirror = max(max_mirror, int(np.max(best_m)))

        return {
            "exact_3pal_5m": hits_exact_3pal_5m,
            "any2_chev_5m": hits_any2cols_chev_5m,
            "mirror_ge11": hits_mirror_ge11,
            "max_mirror": max_mirror,
        }

    mc_global = eval_mc(intra_col=False)
    mc_col = eval_mc(intra_col=True)

    return {
        "r06_matches": r06_matches,
        "total_mirror_matches": total_mirror_matches,
        "toroidal": toroidal_results,
        "mc_global": mc_global,
        "mc_col": mc_col,
    }


def extract_geometric_candidates(mat_chars: np.ndarray) -> tuple[list[str], dict]:
    m_rot = np.roll(mat_chars, -1, axis=0)  # [F1, F2, F3, F4, F5, F6, F0]
    m_19 = np.vectorize(lambda ch: ord(ch) - ord("a") + 1)(m_rot)
    m_08 = m_19 - 1

    cands: list[str] = []
    info = {}

    # 1. Palindromos y M_rot directos
    cands.extend([
        "gefbfeg", "bbbcbbb", "bedcdeb", "eedcdee",
        "7562657", "2223222", "2543452", "5543455",
        "6451546", "1112111", "1432341", "4432344",
        "fcdbbfcccgbfb",
        "".join("".join(r) for r in m_rot),
        "".join("".join(m_rot[:, c]) for c in range(13)),
    ])

    # 2. Zeroed out por simetria espejo (M_rot[r][c] == M_rot[6-r][c])
    zero_keep_f4 = m_rot.copy()
    zero_all = m_rot.copy()
    for r in range(3):
        for c in range(13):
            if m_rot[r, c] == m_rot[6 - r, c]:
                zero_keep_f4[r, c] = "0"
                zero_keep_f4[6 - r, c] = "0"
                zero_all[r, c] = "0"
                zero_all[6 - r, c] = "0"
    # Tambien anular F4 en los ejes palindromicos C06, C07, C12
    for c in (6, 7, 12):
        zero_all[3, c] = "0"

    for label, zm in [("zero_keep_f4", zero_keep_f4), ("zero_all", zero_all)]:
        by_row = "".join("".join(r) for r in zm)
        by_col = "".join("".join(zm[:, c]) for c in range(13))
        info[label] = by_row
        cands.extend([by_row, by_col])
        # Convertir a digitos 1..9 (0->0) y 0..8
        d19 = "".join("0" if ch == "0" else str(ord(ch) - ord("a") + 1) for ch in by_row)
        d19_no0 = d19.replace("0", "")
        cands.extend([d19, d19_no0, by_row.replace("0", "")])

    # 3. 3 filas plegadas (3 x 13 = 39 simbolos) entre (F1,F0), (F2,F6), (F3,F5)
    folded_info = {}
    for base_name, m_num in [("a1..9", m_19), ("a0..8", m_08)]:
        top = m_num[:3]
        bot = m_num[6:3:-1]
        ops = {
            "sum": top + bot,
            "abs_diff": np.abs(top - bot),
            "sub_mod9": (top - bot) % 9,
            "add_mod9": (top + bot) % 9,
            "sub_mod26": (top - bot) % 26,
            "xor": top ^ bot,
        }
        for op_name, arr in ops.items():
            s_39 = "".join(str(x) for x in arr.ravel())
            cands.append(s_39)
            # Con F4 en el centro o al final (52 chars)
            s_f4 = "".join(str(x) for x in m_num[3])
            cands.append(s_39 + s_f4)
            # Mapeado a letras a..i / A..Z
            if op_name in ("sub_mod9", "add_mod9", "abs_diff"):
                s_let = "".join(chr(ord("a") + (int(x) % 9)) for x in arr.ravel())
                cands.append(s_let)
                cands.append(s_let.upper())
            if op_name == "sub_mod26":
                s_az = "".join(chr(ord("A") + int(x)) for x in arr.ravel())
                cands.append(s_az)
                cands.append(s_az.lower())
            if base_name == "a1..9" and op_name in ("sum", "abs_diff", "sub_mod9"):
                folded_info[f"{base_name}_{op_name}"] = s_39
    info["folded"] = folded_info

    # 4. Extraccion por Capas en V (Chevrones paralelos) y Manhattan/Chebyshev alrededor de (3,6) y (3,7)
    chev_k_seqs = []
    for k in range(-3, 16):
        s1 = "".join(m_rot[r, (k + abs(r - 3)) % 13] for r in range(7))
        s2 = "".join(m_rot[r, (k - abs(r - 3)) % 13] for r in range(7))
        chev_k_seqs.extend([s1, s2])
    cands.extend(chev_k_seqs)
    cands.append("".join(chev_k_seqs[:13]))

    for cr, cc in ((3, 6), (3, 7)):
        # Anillos Manhattan y Chebyshev
        by_man = sorted([(abs(r - cr) + abs(c - cc), r, c) for r in range(7) for c in range(13)])
        by_che = sorted([(max(abs(r - cr), abs(c - cc)), r, c) for r in range(7) for c in range(13)])
        cands.append("".join(m_rot[r, c] for _, r, c in by_man))
        cands.append("".join(m_rot[r, c] for _, r, c in by_che))

    return list(dict.fromkeys(cands)), info


def main() -> None:
    t0 = time.time()
    print("=== EXP 633: EJE F4 (SUMA 49), TRIPLE PALINDROMO, ESCANEO TOROIDAL Y PLEGADO ===")
    run_positive_controls()

    dbbi, mat_chars = load_dbbi_matrix()
    stats = statistical_and_toroidal_audit(mat_chars, n_sim=100000)

    print(f"\n[1. Estadistica en M_rot = [F1,F2,F3,F4,F5,F6,F0]]")
    print(f"  Coincidencias r=0<->6 (F1<->F0): {stats['r06_matches']}/13")
    print(f"  Coincidencias espejo totales (r<->6-r): {stats['total_mirror_matches']}/39")
    print(f"  MC Global (100.000 perms de dbbi):")
    print(f"    - Exacto (C06+C12+Chevron palindromos y F1<->F0 >= 5): {stats['mc_global']['exact_3pal_5m']}/100.000 (p={stats['mc_global']['exact_3pal_5m']/100000:.6f})")
    print(f"    - Cualquier par de cols + Chevron palindromos y r06>=5: {stats['mc_global']['any2_chev_5m']}/100.000 (p={stats['mc_global']['any2_chev_5m']/100000:.6f})")
    print(f"    - Coincidencias espejo totales >= 11: {stats['mc_global']['mirror_ge11']}/100.000 (max={stats['mc_global']['max_mirror']})")
    print(f"  MC Intra-columna (100.000 perms preservando muros de 'b'):")
    print(f"    - Exacto (C06+C12+Chevron palindromos y F1<->F0 >= 5): {stats['mc_col']['exact_3pal_5m']}/100.000 (p={stats['mc_col']['exact_3pal_5m']/100000:.6f})")
    print(f"    - Cualquier par de cols + Chevron palindromos y r06>=5: {stats['mc_col']['any2_chev_5m']}/100.000 (p={stats['mc_col']['any2_chev_5m']/100000:.6f})")
    print(f"    - Coincidencias espejo totales >= 11: {stats['mc_col']['mirror_ge11']}/100.000 (max={stats['mc_col']['max_mirror']})")

    tor = stats["toroidal"]
    top_v = sorted(tor, key=lambda x: (x[0], x[3]), reverse=True)[:5]
    top_h = sorted(tor, key=lambda x: x[1], reverse=True)[:3]
    top_c = sorted(tor, key=lambda x: x[2], reverse=True)[:3]
    print("\n[2. Escaneo Toroidal 7x13 (91 traslaciones)]")
    print("  Top 5 Simetria Vertical (r <-> 6-r):", [(f"sr={x[4]},sc={x[5]}", f"v={x[0]}/39", f"pal_cols={x[3]}") for x in top_v])
    print("  Top 3 Simetria Horizontal (c <-> 12-c):", [(f"sr={x[4]},sc={x[5]}", f"h={x[1]}/42") for x in top_h])
    print("  Top 3 Centrosimetria 180° (Yin-Yang):", [(f"sr={x[4]},sc={x[5]}", f"c={x[2]}/45") for x in top_c])

    cands, info = extract_geometric_candidates(mat_chars)
    print(f"\n[3. Plegado y Zeroed Out Natural]")
    print(f"  zero_keep_f4: {info['zero_keep_f4']}")
    print(f"  zero_all:     {info['zero_all']}")
    for k, v in info["folded"].items():
        print(f"  folded {k}: {v}")

    # Evaluar en gsmg_oracle (raw, sha256, dsha256 x sha256/md5)
    pool: set[bytes] = set()
    for s in cands:
        b = s.encode("utf-8")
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
                    print(f"  [HIT] {fn} ({md}) pw={pw[:64]!r} -> {res}")

    print(f"\nRESUMEN EXP 633: cands_str={len(cands)} | pool_bytes={len(pool)} | evals={evals} | hits={hits} | tiempo={time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
