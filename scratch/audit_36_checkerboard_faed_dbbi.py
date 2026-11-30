# -*- coding: utf-8 -*-
"""
Auditoria exhaustiva de tablero straddling (36 parejas x 4 modos = 144 configuraciones)
sobre faed (570), faed[:538] (538), dbbi (91) y dbbi+faed (661), con controles nulos
de 1.000 permutaciones con histograma preservado, analisis de isomorfismo sobre
faed[538:570], recocido simulado (Simulated Annealing / Hill-Climbing) y mapeos
algebraicos del puzzle evaluados en gsmg_oracle.py.
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import os
import random
import re
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import coincurve
import ecdsa

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import gsmg_oracle

SEED = 20261126
N_PERM = 1000
ALPHA9 = "abcdefghi"
CHAR_TO_INT = {c: i for i, c in enumerate(ALPHA9)}
PAIRS_36 = [(i, j) for i in range(9) for j in range(i + 1, 9)]
MODES_4 = (
    "M1_L2R_prefix_allow",
    "M2_L2R_prefix_noself",
    "M3_R2L_suffix_allow",
    "M4_R2L_suffix_noself",
)

TARGET_LOCK_FILES = (
    "ct_salphaseion.txt",
    "ct_p32_trailing.txt",
    "ct_cosmic.txt",
)


def log(msg: str = "") -> None:
    print(msg, flush=True)


# ==============================================================================
# 0. CONTROLES POSITIVOS OBLIGATORIOS
# ==============================================================================

def verify_positive_controls() -> dict:
    """Valida ct_phase2.txt, ct_phase32.txt, y primitivas secp256k1 de gsmg_oracle."""
    log("=== 0. CONTROLES POSITIVOS (gsmg_oracle) ===")

    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2, md="sha256")
    assert res_p2 and res_p2["valido"] and res_p2["accepted"] and res_p2["tipo"] == "ASCII_TEXT"
    assert res_p2["racha"] >= 24

    with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
        ct_p32 = base64.b64decode(b"".join(f.read().split()))
    pw_p32 = hashlib.sha256(
        b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    ).hexdigest().encode("ascii")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, pw_p32, md="sha256")
    assert res_p32 and res_p32["valido"] and res_p32["accepted"] and res_p32["tipo"] == "ASCII_TEXT"
    assert res_p32["racha"] >= 24

    # Verificacion secp256k1 con vector conocido (k=1 -> generador G de secp256k1)
    k1 = (1).to_bytes(32, "big")
    sk1 = ecdsa.SigningKey.from_secret_exponent(1, curve=ecdsa.SECP256k1)
    x1 = sk1.verifying_key.pubkey.point.x()
    y1 = sk1.verifying_key.pubkey.point.y()
    pub1_comp = (b"\x02" if y1 % 2 == 0 else b"\x03") + x1.to_bytes(32, "big")
    h160_g = gsmg_oracle.pubkey_to_hash160(pub1_comp)
    assert h160_g == bytes.fromhex("751e76e8199196d454941c45d1b3a323f1433bd6")
    assert gsmg_oracle.check_secp256k1_privkey(b"\x00" * 32) == (False, None)
    assert gsmg_oracle.check_secp256k1_privkey(k1) == (False, None)
    assert gsmg_oracle.check_secp256k1_matches(b"\x01" * 64) is None
    assert gsmg_oracle.HASH160_HALF == bytes.fromhex("a9553269572a317e39f0f518cb87c1a0ee1dbae4")
    assert gsmg_oracle.HASH160_LUCY == bytes.fromhex("4bc468447fe1b048ad030a2f9a125478eabc4ed6")

    # Equivalencia exacta coincurve <-> ecdsa (gsmg_oracle)
    _pk1 = coincurve.PublicKey.from_valid_secret(k1)
    assert _pk1.format(compressed=True) == pub1_comp
    assert gsmg_oracle.pubkey_to_hash160(_pk1.format(compressed=True)) == h160_g

    locks = {}
    for fn in TARGET_LOCK_FILES:
        with open(os.path.join(BASE_DIR, fn), "rb") as f:
            locks[fn] = base64.b64decode(b"".join(f.read().split()))
        assert locks[fn].startswith(b"Salted__")

    log(
        f"[OK] ct_phase2 (tipo={res_p2['tipo']}, racha={res_p2['racha']}), "
        f"ct_phase32 (tipo={res_p32['tipo']}, racha={res_p32['racha']}), "
        f"secp256k1 vector G=0x751e76e8... verificado, {len(locks)} candados cargados."
    )
    return locks


# ==============================================================================
# 1. CARGA Y VERIFICACION EXACTA DE dbbi Y faed
# ==============================================================================

def load_and_verify_blocks():
    """Carga sopa_salphaseion_cruda.txt y bloques_salphaseion.json y valida longitudes/composicion."""
    with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
        sopa = f.read().strip()
    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)

    dbbi = sopa[:91]
    faed = sopa[195:765]

    assert dbbi == bloques["dbbi"], "Mismatch dbbi entre sopa y json"
    assert faed == bloques["faed"], "Mismatch faed entre sopa y json"
    assert len(dbbi) == 91
    assert len(faed) == 570
    assert set(dbbi).issubset(set(ALPHA9))
    assert set(faed).issubset(set(ALPHA9))

    tail_32 = faed[538:570]
    assert tail_32 == "bccahhbiibibbibdcbahaidhfahiihic"
    assert len(tail_32) == 32
    assert tail_32.count("e") == 0 and tail_32.count("g") == 0 and tail_32.count("i") == 8

    log("\n=== 1. VERIFICACION EXACTA DE dbbi Y faed ===")
    log(f"dbbi len={len(dbbi)} | hist={dict(sorted(Counter(dbbi).items()))}")
    log(f"faed len={len(faed)} | hist={dict(sorted(Counter(faed).items()))}")
    log(f"faed[:538] len={len(faed[:538])} | hist={dict(sorted(Counter(faed[:538]).items()))}")
    log(f"faed[538:570] len={len(tail_32)} | '{tail_32}' | hist={dict(sorted(Counter(tail_32).items()))}")
    log(f"Frontera faed[530:545] = '{faed[530:545]}' (nota: faed[537]='{faed[537]}')")
    return dbbi, faed


# ==============================================================================
# 2. TOKENIZACION STRADDLING (4 MODOS) Y METRICAS
# ==============================================================================

def encode_seq(s: str) -> list[int]:
    return [CHAR_TO_INT[c] for c in s]


def is_self_tok(tok_id: int, p1: int, p2: int) -> bool:
    if tok_id < 9:
        return False
    first = (tok_id - 9) // 9
    second = (tok_id - 9) % 9
    return (first == p1 or first == p2) and (second == p1 or second == p2)


def tok_id_to_str(tok_id: int) -> str:
    if tok_id < 9:
        return ALPHA9[tok_id]
    a = (tok_id - 9) // 9
    b = (tok_id - 9) % 9
    return ALPHA9[a] + ALPHA9[b]


def tokenize_pair_all_modes(arr: list[int], p1: int, p2: int):
    """
    Retorna para la pareja (p1, p2) los 4 modos documentados:
      M1_L2R_prefix_allow : prefijo p+x L2R, permite auto-pares (<=25 simbolos)
      M2_L2R_prefix_noself: prefijo p+x L2R, separa/filtra auto-pares pp' (<=21 simbolos)
      M3_R2L_suffix_allow : sufijo x+p R2L (orden directo), permite auto-pares (<=25 simbolos)
      M4_R2L_suffix_noself: sufijo x+p R2L (orden directo), separa/filtra auto-pares pp' (<=21 simbolos)
    Cada entrada: (tokens_int, residual, n_self)
    """
    n = len(arr)

    # L2R prefix p + x
    t_l2r = []
    i = 0
    res_l2r = 0
    while i < n:
        c = arr[i]
        if c == p1 or c == p2:
            if i + 1 < n:
                t_l2r.append(9 + c * 9 + arr[i + 1])
                i += 2
            else:
                res_l2r = 1
                i += 1
        else:
            t_l2r.append(c)
            i += 1

    self_set = {
        9 + p1 * 9 + p1,
        9 + p1 * 9 + p2,
        9 + p2 * 9 + p1,
        9 + p2 * 9 + p2,
    }
    t_l2r_noself = [t for t in t_l2r if t not in self_set]
    n_self_l2r = len(t_l2r) - len(t_l2r_noself)

    # R2L suffix x + p (escaneo derecha a izquierda, luego se invierte para preservar orden temporal)
    t_r2l_rev = []
    i = n - 1
    res_r2l = 0
    while i >= 0:
        c = arr[i]
        if c == p1 or c == p2:
            if i - 1 >= 0:
                t_r2l_rev.append(9 + arr[i - 1] * 9 + c)
                i -= 2
            else:
                res_r2l = 1
                i -= 1
        else:
            t_r2l_rev.append(c)
            i -= 1
    t_r2l = t_r2l_rev[::-1]
    t_r2l_noself = [t for t in t_r2l if t not in self_set]
    n_self_r2l = len(t_r2l) - len(t_r2l_noself)

    return {
        "M1_L2R_prefix_allow": (t_l2r, res_l2r, n_self_l2r),
        "M2_L2R_prefix_noself": (t_l2r_noself, res_l2r, n_self_l2r),
        "M3_R2L_suffix_allow": (t_r2l, res_r2l, n_self_r2l),
        "M4_R2L_suffix_noself": (t_r2l_noself, res_r2l, n_self_r2l),
    }


def tokenize_non_greedy_noself(arr: list[int], p1: int, p2: int, direction: str):
    """
    Variante alternativa de verificacion: si s[i] in {p1,p2} y el siguiente tambien
    es escape, s[i] no consume al siguiente (se separa como no emparejado) y avanza 1.
    """
    n = len(arr)
    toks = []
    n_skipped_esc = 0
    res = 0
    if direction == "L2R":
        i = 0
        while i < n:
            c = arr[i]
            if c == p1 or c == p2:
                if i + 1 < n:
                    nxt = arr[i + 1]
                    if nxt == p1 or nxt == p2:
                        n_skipped_esc += 1
                        i += 1
                    else:
                        toks.append(9 + c * 9 + nxt)
                        i += 2
                else:
                    res = 1
                    i += 1
            else:
                toks.append(c)
                i += 1
    else:
        i = n - 1
        rev = []
        while i >= 0:
            c = arr[i]
            if c == p1 or c == p2:
                if i - 1 >= 0:
                    prv = arr[i - 1]
                    if prv == p1 or prv == p2:
                        n_skipped_esc += 1
                        i -= 1
                    else:
                        rev.append(9 + prv * 9 + c)
                        i -= 2
                else:
                    res = 1
                    i -= 1
            else:
                rev.append(c)
                i -= 1
        toks = rev[::-1]
    return toks, res, n_skipped_esc


def compute_metrics(toks: list[int]) -> tuple[int, int, float, float, float, float]:
    """
    Retorna: (N, U, IC, H_cond, bi_rep_rate, tri_rep_rate)
    donde H_cond = H(X_t | X_{t-1}) = H(X_{t-1}, X_t) - H(X_{t-1}).
    """
    n = len(toks)
    if n < 3:
        c1 = Counter(toks)
        ic = sum(v * (v - 1) for v in c1.values()) / (n * (n - 1)) if n >= 2 else 0.0
        return n, len(c1), ic, 0.0, 0.0, 0.0

    c1 = Counter(toks)
    u = len(c1)
    ic = sum(v * (v - 1) for v in c1.values()) / (n * (n - 1))

    nb = n - 1
    c_prev = {}
    c_bi = {}
    prev = toks[0]
    for cur in toks[1:]:
        c_prev[prev] = c_prev.get(prev, 0) + 1
        bi = (prev << 7) | cur
        c_bi[bi] = c_bi.get(bi, 0) + 1
        prev = cur

    log2 = math.log2
    h_prev = 0.0
    for v in c_prev.values():
        p = v / nb
        h_prev -= p * log2(p)

    h_bi = 0.0
    for v in c_bi.values():
        p = v / nb
        h_bi -= p * log2(p)

    h_cond = max(0.0, h_bi - h_prev)
    bi_rep = (nb - len(c_bi)) / nb

    nt = n - 2
    tri_set = set()
    a, b = toks[0], toks[1]
    for c in toks[2:]:
        tri_set.add((a << 14) | (b << 7) | c)
        a, b = b, c
    tri_rep = (nt - len(tri_set)) / nt

    return n, u, ic, h_cond, bi_rep, tri_rep


def eval_all_144(s: str) -> list[dict]:
    arr = encode_seq(s)
    rows = []
    for p1, p2 in PAIRS_36:
        pair_str = ALPHA9[p1] + ALPHA9[p2]
        res_modes = tokenize_pair_all_modes(arr, p1, p2)
        for mode in MODES_4:
            toks, residual, n_self = res_modes[mode]
            n, u, ic, h_cond, bi_rep, tri_rep = compute_metrics(toks)
            rows.append({
                "pair": pair_str,
                "p1": p1,
                "p2": p2,
                "mode": mode,
                "N": n,
                "U": u,
                "res": residual,
                "n_self": n_self,
                "IC": ic,
                "H2": h_cond,
                "bi_rep": bi_rep,
                "tri_rep": tri_rep,
            })
    return rows


# ==============================================================================
# 3. SIMULACION NULA (1.000 PERMUTACIONES POR HISTOGRAMA EXACTO)
# ==============================================================================

def _null_worker(args):
    base_arr, perm_indices, seed_base = args
    n_configs = len(PAIRS_36) * len(MODES_4)
    out = []
    for idx in perm_indices:
        rng = random.Random(seed_base + idx)
        arr = list(base_arr)
        rng.shuffle(arr)
        ic_vec = [0.0] * n_configs
        h2_vec = [0.0] * n_configs
        n_vec = [0] * n_configs
        bi_vec = [0.0] * n_configs
        tri_vec = [0.0] * n_configs
        c_idx = 0
        for p1, p2 in PAIRS_36:
            res_modes = tokenize_pair_all_modes(arr, p1, p2)
            for mode in MODES_4:
                toks, _, _ = res_modes[mode]
                n, _, ic, h_cond, bi_rep, tri_rep = compute_metrics(toks)
                ic_vec[c_idx] = ic
                h2_vec[c_idx] = h_cond
                n_vec[c_idx] = n
                bi_vec[c_idx] = bi_rep
                tri_vec[c_idx] = tri_rep
                c_idx += 1
        out.append((ic_vec, h2_vec, n_vec, bi_vec, tri_vec))
    return out


def run_null_permutations(s: str, obs_rows: list[dict], label: str, n_perm: int = N_PERM, seed_base: int = SEED):
    t0 = time.perf_counter()
    base_arr = encode_seq(s)
    n_cfg = len(obs_rows)
    n_workers = min(12, max(1, (os.cpu_count() or 4) - 2))
    chunks = [[] for _ in range(n_workers)]
    for i in range(n_perm):
        chunks[i % n_workers].append(i)

    ic_mat = [[0.0] * n_cfg for _ in range(n_perm)]
    h2_mat = [[0.0] * n_cfg for _ in range(n_perm)]
    n_mat = [[0] * n_cfg for _ in range(n_perm)]
    bi_mat = [[0.0] * n_cfg for _ in range(n_perm)]
    tri_mat = [[0.0] * n_cfg for _ in range(n_perm)]

    tasks = [(base_arr, ch, seed_base) for ch in chunks if ch]
    row_idx = 0
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for res_chunk in ex.map(_null_worker, tasks):
            for ic_v, h2_v, n_v, bi_v, tri_v in res_chunk:
                ic_mat[row_idx] = ic_v
                h2_mat[row_idx] = h2_v
                n_mat[row_idx] = n_v
                bi_mat[row_idx] = bi_v
                tri_mat[row_idx] = tri_v
                row_idx += 1

    # Medias y desviaciones estandar por configuracion
    mu_ic = [0.0] * n_cfg
    sd_ic = [0.0] * n_cfg
    mu_h2 = [0.0] * n_cfg
    sd_h2 = [0.0] * n_cfg
    mu_n = [0.0] * n_cfg
    mu_bi = [0.0] * n_cfg
    mu_tri = [0.0] * n_cfg

    for c in range(n_cfg):
        col_ic = [ic_mat[b][c] for b in range(n_perm)]
        col_h2 = [h2_mat[b][c] for b in range(n_perm)]
        col_n = [n_mat[b][c] for b in range(n_perm)]
        col_bi = [bi_mat[b][c] for b in range(n_perm)]
        col_tri = [tri_mat[b][c] for b in range(n_perm)]
        m_ic = sum(col_ic) / n_perm
        m_h2 = sum(col_h2) / n_perm
        v_ic = sum((x - m_ic) ** 2 for x in col_ic) / max(1, n_perm - 1)
        v_h2 = sum((x - m_h2) ** 2 for x in col_h2) / max(1, n_perm - 1)
        mu_ic[c] = m_ic
        sd_ic[c] = math.sqrt(v_ic) if v_ic > 0 else 1e-12
        mu_h2[c] = m_h2
        sd_h2[c] = math.sqrt(v_h2) if v_h2 > 0 else 1e-12
        mu_n[c] = sum(col_n) / n_perm
        mu_bi[c] = sum(col_bi) / n_perm
        mu_tri[c] = sum(col_tri) / n_perm

    # Estadisticos max-T por permutacion (para p-valor corregido por 144 pruebas)
    max_z_ic_null = [0.0] * n_perm
    max_neg_z_h2_null = [0.0] * n_perm
    max_abs_z_ic_null = [0.0] * n_perm
    max_abs_z_h2_null = [0.0] * n_perm

    for b in range(n_perm):
        m_ic_b = -1e9
        m_h2_b = -1e9
        ma_ic_b = 0.0
        ma_h2_b = 0.0
        for c in range(n_cfg):
            z_ic_bc = (ic_mat[b][c] - mu_ic[c]) / sd_ic[c]
            z_h2_bc = (h2_mat[b][c] - mu_h2[c]) / sd_h2[c]
            if z_ic_bc > m_ic_b:
                m_ic_b = z_ic_bc
            if -z_h2_bc > m_h2_b:
                m_h2_b = -z_h2_bc
            if abs(z_ic_bc) > ma_ic_b:
                ma_ic_b = abs(z_ic_bc)
            if abs(z_h2_bc) > ma_h2_b:
                ma_h2_b = abs(z_h2_bc)
        max_z_ic_null[b] = m_ic_b
        max_neg_z_h2_null[b] = m_h2_b
        max_abs_z_ic_null[b] = ma_ic_b
        max_abs_z_h2_null[b] = ma_h2_b

    enriched = []
    for c, row in enumerate(obs_rows):
        z_ic = (row["IC"] - mu_ic[c]) / sd_ic[c]
        z_h2 = (row["H2"] - mu_h2[c]) / sd_h2[c]

        ge_ic = sum(1 for b in range(n_perm) if ic_mat[b][c] >= row["IC"])
        le_h2 = sum(1 for b in range(n_perm) if h2_mat[b][c] <= row["H2"])
        abs_ic = sum(1 for b in range(n_perm) if abs(ic_mat[b][c] - mu_ic[c]) / sd_ic[c] >= abs(z_ic))
        abs_h2 = sum(1 for b in range(n_perm) if abs(h2_mat[b][c] - mu_h2[c]) / sd_h2[c] >= abs(z_h2))

        p_ic_ind = (1 + ge_ic) / (n_perm + 1)
        p_h2_ind = (1 + le_h2) / (n_perm + 1)
        p_ic_2s = (1 + abs_ic) / (n_perm + 1)
        p_h2_2s = (1 + abs_h2) / (n_perm + 1)

        p_ic_max = (1 + sum(1 for m in max_z_ic_null if m >= z_ic)) / (n_perm + 1)
        p_h2_max = (1 + sum(1 for m in max_neg_z_h2_null if m >= -z_h2)) / (n_perm + 1)
        p_ic_max_2s = (1 + sum(1 for m in max_abs_z_ic_null if m >= abs(z_ic))) / (n_perm + 1)
        p_h2_max_2s = (1 + sum(1 for m in max_abs_z_h2_null if m >= abs(z_h2))) / (n_perm + 1)

        new_row = dict(row)
        new_row.update({
            "mu_N": mu_n[c],
            "mu_IC": mu_ic[c],
            "sd_IC": sd_ic[c],
            "z_IC": z_ic,
            "p_IC_ind": p_ic_ind,
            "p_IC_2s": p_ic_2s,
            "p_IC_max": p_ic_max,
            "p_IC_max2s": p_ic_max_2s,
            "mu_H2": mu_h2[c],
            "sd_H2": sd_h2[c],
            "z_H2": z_h2,
            "p_H2_ind": p_h2_ind,
            "p_H2_2s": p_h2_2s,
            "p_H2_max": p_h2_max,
            "p_H2_max2s": p_h2_max_2s,
            "mu_bi_rep": mu_bi[c],
            "mu_tri_rep": mu_tri[c],
        })
        enriched.append(new_row)

    elapsed = time.perf_counter() - t0
    log(f"[Null {label}] {n_perm} permutaciones x {n_cfg} configs completado en {elapsed:.2f}s")
    return enriched


# ==============================================================================
# 4. ISOMORFISMO DE PATRONES SOBRE faed[538:570]
# ==============================================================================

def canon_pattern(seq: str) -> tuple[int, ...]:
    mp = {}
    out = []
    for ch in seq:
        if ch not in mp:
            mp[ch] = len(mp)
        out.append(mp[ch])
    return tuple(out)


def search_isomorphisms(faed: str) -> list[str]:
    log("\n=== 4A. ANALISIS DE TOKENIZACION ('e','g') E ISOMORFISMOS DE faed[538:570] ===")
    arr_faed = encode_seq(faed)
    eg_modes = tokenize_pair_all_modes(arr_faed, CHAR_TO_INT["e"], CHAR_TO_INT["g"])
    for m in MODES_4:
        toks, res, n_self = eg_modes[m]
        tok_strs = [tok_id_to_str(t) for t in toks]
        log(f"  {m:22s}: N={len(toks)}, U={len(set(toks))}, res={res}, n_self={n_self}")
        log(f"    ultimos 36 tokens: {' '.join(tok_strs[-36:])}")

    # Variante no-codiciosa para ('e','g')
    for d in ("L2R", "R2L"):
        tk, r, sk = tokenize_non_greedy_noself(arr_faed, CHAR_TO_INT["e"], CHAR_TO_INT["g"], d)
        n, u, ic, h2, br, tr = compute_metrics(tk)
        log(f"  non_greedy_{d:3s}_noself  : N={n}, U={u}, res={r}, skipped_esc={sk}, IC={ic:.6f}, H2={h2:.5f}")

    tail32 = faed[538:570]
    tail31 = faed[539:570]
    pat_32 = canon_pattern(tail32)
    pat_31 = canon_pattern(tail31)
    pat_ibibbib = canon_pattern("ibibbib")    # (0,1,0,1,1,0,1)
    pat_hiihic = canon_pattern("hiihic")      # (0,1,1,0,1,2)
    pat_bcca15 = canon_pattern("bccahhbiibibbib")
    pat_dcba = canon_pattern("dcba")          # (0,1,2,3)

    log(f"  tail32 = '{tail32}' (len=32, U=7, pat={pat_32})")
    log(f"  subpatrones: ibibbib={pat_ibibbib}, hiihic={pat_hiihic}, bccahhbiibibbib={pat_bcca15}")

    # Cargar corpus del proyecto
    corpus_files = [
        ("hj_docs_WALKTHROUGH.md", os.path.join(BASE_DIR, "hj_docs_WALKTHROUGH.md")),
        ("cosmic_pages_1_25.txt", os.path.join(BASE_DIR, "scratch", "cosmic_pages_1_25.txt")),
        ("cosmic_end_pages.txt", os.path.join(BASE_DIR, "scratch", "cosmic_end_pages.txt")),
    ]

    exact_32_hits = []
    exact_31_hits = []
    low_u_32_windows = []
    subpat_hits_corpus = []

    for cname, cpath in corpus_files:
        if not os.path.exists(cpath):
            continue
        with open(cpath, "r", encoding="utf-8", errors="ignore") as f:
            txt = f.read().upper()
        alpha_only = re.sub(r"[^A-Z]", "", txt)
        alpha_noj = alpha_only.replace("J", "I")
        faed_up = faed.upper()
        for variant_name, stream in (("A-Z", alpha_only), ("I=J", alpha_noj)):
            L = len(stream)
            for idx in range(L - 32 + 1):
                w32 = stream[idx:idx + 32]
                if w32 in faed_up:
                    continue
                if len(set(w32)) <= 7:
                    low_u_32_windows.append((cname, variant_name, len(set(w32)), w32))
                    if canon_pattern(w32) == pat_32:
                        exact_32_hits.append((cname, variant_name, w32))
                if w32[:31] not in faed_up and canon_pattern(w32[:31]) == pat_31:
                    exact_31_hits.append((cname, variant_name, w32[:31]))
                if w32[:15] not in faed_up and canon_pattern(w32[:15]) == pat_bcca15:
                    subpat_hits_corpus.append((cname, variant_name, "bcca15", w32[:15]))

    log(f"  Corpus texto (walkthrough + cosmic PDF): exact_32_hits={len(exact_32_hits)}, exact_31_hits={len(exact_31_hits)}, ventanas_32_con_U<=7={len(low_u_32_windows)}, bcca15_hits={len(subpat_hits_corpus)}")
    for item in exact_32_hits[:6]:
        log(f"    exact_32_hit: {item}")
    for item in low_u_32_windows[:6]:
        log(f"    ventana U<=7: {item}")

    # Buscar en wordlist_bip39.txt y english_ngrams_candidate.txt (333.333 palabras)
    bip39_words = []
    bip39_path = os.path.join(BASE_DIR, "wordlist_bip39.txt")
    if os.path.exists(bip39_path):
        with open(bip39_path, "r", encoding="utf-8") as f:
            bip39_words = [w.strip().upper() for w in f if w.strip()]

    eng_words = []
    eng_path = os.path.join(BASE_DIR, "english_ngrams_candidate.txt")
    if os.path.exists(eng_path):
        with open(eng_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                parts = line.strip().split()
                if parts and parts[0].isalpha():
                    eng_words.append((parts[0].upper(), int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 1))

    # Palabras simples compatibles con ABABBAB (len=7) y CAACAD (len=6)
    single_ababbab = [w for w, _ in eng_words if len(w) == 7 and canon_pattern(w) == pat_ibibbib]
    single_caacad = [w for w, _ in eng_words if len(w) == 6 and canon_pattern(w) == pat_hiihic]
    single_bcca15 = [w for w, _ in eng_words if len(w) == 15 and canon_pattern(w) == pat_bcca15]
    bip_ababbab = [w for w in bip39_words if len(w) == 7 and canon_pattern(w) == pat_ibibbib]
    bip_caacad = [w for w in bip39_words if len(w) == 6 and canon_pattern(w) == pat_hiihic]

    # Tambien palabras que contienen el patron como subcadena (ej. 7+ letras)
    substr_ababbab = []
    for w, cnt in eng_words[:50000]:
        if len(w) >= 7:
            for k in range(len(w) - 6):
                if canon_pattern(w[k:k+7]) == pat_ibibbib:
                    substr_ababbab.append((w, cnt))
                    break

    substr_caacad = []
    for w, cnt in eng_words[:50000]:
        if len(w) >= 6:
            for k in range(len(w) - 5):
                if canon_pattern(w[k:k+6]) == pat_hiihic:
                    substr_caacad.append((w, cnt))
                    break

    log(f"  Palabras simples english_ngrams (333k): ABABBAB={single_ababbab[:15]} (total {len(single_ababbab)}), CAACAD={single_caacad[:15]} (total {len(single_caacad)}), bcca15={single_bcca15}")
    log(f"  Palabras BIP39: ABABBAB={bip_ababbab}, CAACAD={bip_caacad}")
    log(f"  Top-50k palabras con subcadena ABABBAB ({len(substr_ababbab)}): {[w for w, _ in substr_ababbab[:15]]}")
    log(f"  Top-50k palabras con subcadena CAACAD  ({len(substr_caacad)}): {[w for w, _ in substr_caacad[:15]]}")

    # Combinaciones de palabras del puzzle y palabras inglesas (filtrando por max distintas primero)
    top_words = [w for w, _ in eng_words[:20000] if len(w) <= 7]
    by_len_2 = {}
    by_len_4 = {}
    for w in top_words:
        u_w = len(set(w))
        if u_w <= 2:
            by_len_2.setdefault(len(w), []).append(w)
        if u_w <= 4:
            by_len_4.setdefault(len(w), []).append(w)

    phrase_ababbab = []
    for l1 in range(1, 7):
        l2 = 7 - l1
        for w1 in by_len_2.get(l1, [])[:200]:
            for w2 in by_len_2.get(l2, [])[:200]:
                s = w1 + w2
                if len(set(s)) == 2 and canon_pattern(s) == pat_ibibbib:
                    phrase_ababbab.append(f"{w1} {w2}")
                    if len(phrase_ababbab) >= 20:
                        break
            if len(phrase_ababbab) >= 20:
                break
        if len(phrase_ababbab) >= 20:
            break

    phrase_caacad = []
    for l1 in range(1, 6):
        l2 = 6 - l1
        for w1 in by_len_4.get(l1, [])[:600]:
            for w2 in by_len_4.get(l2, [])[:600]:
                s = w1 + w2
                if len(set(s)) == 4 and canon_pattern(s) == pat_hiihic:
                    phrase_caacad.append(f"{w1} {w2}")
                    if len(phrase_caacad) >= 20:
                        break
            if len(phrase_caacad) >= 20:
                break
        if len(phrase_caacad) >= 20:
            break

    log(f"  Pares de palabras top-250/len para ABABBAB: {phrase_ababbab[:15]}")
    log(f"  Pares de palabras top-250/len para CAACAD:  {phrase_caacad[:15]}")

    # Extraer candidatos del texto si hubiese hits
    cands = []
    for _, _, w in exact_32_hits + exact_31_hits:
        cands.append(w)
    for w in single_ababbab[:20] + single_caacad[:20]:
        cands.append(w)
    return cands


# ==============================================================================
# 5. RECOCIDO SIMULADO (SIMULATED ANNEALING) EN INGLES, BASE32 Y HEX
# ==============================================================================

def load_scorers():
    """Carga quadgrams_generated.tsv y construye tabla rapida de bigramas desde english_ngrams_candidate.txt."""
    q_path = os.path.join(BASE_DIR, "quadgrams_generated.tsv")
    quads = {}
    min_q = -5.0
    with open(q_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) == 2:
                q = parts[0].upper()
                if len(q) == 4 and q.isalpha():
                    val = float(parts[1])
                    quads[q] = val
                    if val < min_q:
                        min_q = val
    q_floor = min_q - 2.5

    # Bigramas ponderados desde english_ngrams_candidate.txt (top 50.000 palabras)
    bi_counts = Counter()
    e_path = os.path.join(BASE_DIR, "english_ngrams_candidate.txt")
    with open(e_path, "r", encoding="utf-8", errors="ignore") as f:
        for idx, line in enumerate(f):
            if idx >= 50000:
                break
            parts = line.strip().split()
            if len(parts) == 2 and parts[0].isalpha():
                w = parts[0].upper()
                cnt = int(parts[1])
                for k in range(len(w) - 1):
                    bi_counts[w[k:k+2]] += cnt
    tot_bi = sum(bi_counts.values())
    bi_floor = math.log10(0.01 / max(1, tot_bi))
    bigrams = {k: math.log10(v / tot_bi) for k, v in bi_counts.items()}

    # Indexar en tabla fija 26x26 y dict 4-gram
    log(f"\n[Scorers] Quadgrams={len(quads)} (floor={q_floor:.3f}), Bigrams={len(bigrams)} (floor={bi_floor:.3f})")
    return quads, q_floor, bigrams, bi_floor


def score_english(text: str, quads: dict, q_floor: float, bigrams: dict, bi_floor: float) -> float:
    n = len(text)
    if n < 4:
        return -999.0
    sc_q = 0.0
    q_get = quads.get
    for i in range(n - 3):
        sc_q += q_get(text[i:i+4], q_floor)
    sc_b = 0.0
    b_get = bigrams.get
    for i in range(n - 1):
        sc_b += b_get(text[i:i+2], bi_floor)
    # Normalizado por longitud + bono ligero de bigramas
    return (sc_q / (n - 3)) + 0.15 * (sc_b / (n - 1))


def sa_english(toks: list[int], target_alpha: str, quads: dict, q_floor: float, bigrams: dict, bi_floor: float,
               restarts: int = 16, steps: int = 8000, seed: int = SEED):
    """Recocido simulado incremental optimizando la asignacion inyectiva de tokens -> alfabeto ingles."""
    rng = random.Random(seed)
    uniq = sorted(set(toks))
    u = len(uniq)
    if u > len(target_alpha):
        return -999.0, ""
    tok_to_u = {t: i for i, t in enumerate(uniq)}
    seq_u = [tok_to_u[t] for t in toks]
    n = len(seq_u)

    cnt = Counter(seq_u)
    freq_u = [x for x, _ in cnt.most_common()]
    eng_freq = [c for c in "ETAOINSHRDLCUMWFGYPBVKXQZ" if c in target_alpha]
    rem_pool = [c for c in target_alpha if c not in eng_freq]
    eng_freq.extend(rem_pool)

    ch_to_idx = {chr(65 + k): k for k in range(26)}
    bi_tbl = [bi_floor] * (26 * 26)
    for bg, val in bigrams.items():
        bi_tbl[ch_to_idx[bg[0]] * 26 + ch_to_idx[bg[1]]] = val
    q_int = {
        (ch_to_idx[q[0]] << 15) | (ch_to_idx[q[1]] << 10) | (ch_to_idx[q[2]] << 5) | ch_to_idx[q[3]]: val
        for q, val in quads.items()
    }
    q_get = q_int.get

    alpha_idx_list = [ch_to_idx[c] for c in target_alpha]
    m = len(alpha_idx_list)
    best_global_sc = -1e9
    best_global_pt = ""

    inv_n3 = 1.0 / max(1, n - 3)
    inv_n1 = 0.15 / max(1, n - 1)
    eng_idx_freq = [ch_to_idx[c] for c in eng_freq]

    # Precomputar posiciones afectadas por cada simbolo u_idx (para evaluacion delta O(freq))
    pos_of = [[] for _ in range(m)]
    touch_q = [set() for _ in range(m)]
    touch_b = [set() for _ in range(m)]
    for idx_pos, u_sym in enumerate(seq_u):
        pos_of[u_sym].append(idx_pos)
        for k in range(max(0, idx_pos - 3), min(n - 4, idx_pos) + 1):
            touch_q[u_sym].add(k)
        for k in range(max(0, idx_pos - 1), min(n - 2, idx_pos) + 1):
            touch_b[u_sym].add(k)
    touch_q_list = [sorted(s) for s in touch_q]
    touch_b_list = [sorted(s) for s in touch_b]

    for r in range(restarts):
        if r == 0:
            perm = list(alpha_idx_list)
            for idx_pos, u_idx in enumerate(freq_u):
                perm[u_idx] = eng_idx_freq[idx_pos]
            used = set(perm[:u])
            unused = [c for c in alpha_idx_list if c not in used]
            perm = perm[:u] + unused
        else:
            perm = list(alpha_idx_list)
            rng.shuffle(perm)

        mapped = [perm[idx] for idx in seq_u]
        cur_q = sum(
            q_get((mapped[k] << 15) | (mapped[k + 1] << 10) | (mapped[k + 2] << 5) | mapped[k + 3], q_floor)
            for k in range(n - 3)
        )
        cur_b = sum(bi_tbl[mapped[k] * 26 + mapped[k + 1]] for k in range(n - 1))
        cur_sc = cur_q * inv_n3 + cur_b * inv_n1
        best_sc = cur_sc
        best_perm = list(perm)

        t_start = 0.45
        t_end = 0.008
        for step in range(steps):
            temp = t_start * ((t_end / t_start) ** (step / steps))
            i = rng.randrange(u)
            j = rng.randrange(m)
            while j == i:
                j = rng.randrange(m)

            if j < u:
                qs = sorted(touch_q[i] | touch_q[j])
                bs = sorted(touch_b[i] | touch_b[j])
            else:
                qs = touch_q_list[i]
                bs = touch_b_list[i]

            old_q = sum(
                q_get((mapped[k] << 15) | (mapped[k + 1] << 10) | (mapped[k + 2] << 5) | mapped[k + 3], q_floor)
                for k in qs
            )
            old_b = sum(bi_tbl[mapped[k] * 26 + mapped[k + 1]] for k in bs)

            vi, vj = perm[i], perm[j]
            perm[i], perm[j] = vj, vi
            for p_idx in pos_of[i]:
                mapped[p_idx] = vj
            if j < u:
                for p_idx in pos_of[j]:
                    mapped[p_idx] = vi

            new_q = sum(
                q_get((mapped[k] << 15) | (mapped[k + 1] << 10) | (mapped[k + 2] << 5) | mapped[k + 3], q_floor)
                for k in qs
            )
            new_b = sum(bi_tbl[mapped[k] * 26 + mapped[k + 1]] for k in bs)

            nxt_q = cur_q - old_q + new_q
            nxt_b = cur_b - old_b + new_b
            new_sc = nxt_q * inv_n3 + nxt_b * inv_n1
            delta = new_sc - cur_sc
            if delta >= 0 or rng.random() < math.exp(delta / temp):
                cur_q, cur_b, cur_sc = nxt_q, nxt_b, new_sc
                if cur_sc > best_sc:
                    best_sc = cur_sc
                    best_perm = list(perm)
            else:
                perm[i], perm[j] = vi, vj
                for p_idx in pos_of[i]:
                    mapped[p_idx] = vi
                if j < u:
                    for p_idx in pos_of[j]:
                        mapped[p_idx] = vj

        if best_sc > best_global_sc:
            best_global_sc = best_sc
            best_global_pt = "".join(chr(65 + best_perm[idx]) for idx in seq_u)

    return best_global_sc, best_global_pt


def sa_base32(toks: list[int], quads: dict, q_floor: float, bigrams: dict, bi_floor: float,
              restarts: int = 8, steps: int = 2500, seed: int = SEED + 77):
    """Recocido simulado mapeando tokens a simbolos Base32 maximizando imprimibilidad ASCII de b32decode."""
    b32_alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
    rng = random.Random(seed)
    uniq = sorted(set(toks))
    u = len(uniq)
    if u > 32:
        return -999.0, "", b""
    tok_to_u = {t: i for i, t in enumerate(uniq)}
    seq_u = [tok_to_u[t] for t in toks]
    pad_len = (len(seq_u) // 8) * 8
    seq_u = seq_u[:pad_len]
    if pad_len < 16:
        return -999.0, "", b""

    def eval_b32(perm_idx):
        # Decodificacion directa por bloques de 8 simbolos de 5 bits -> 5 bytes
        pr_cnt = 0
        raw_bytes = bytearray()
        for k in range(0, pad_len, 8):
            v0 = perm_idx[seq_u[k]]
            v1 = perm_idx[seq_u[k + 1]]
            v2 = perm_idx[seq_u[k + 2]]
            v3 = perm_idx[seq_u[k + 3]]
            v4 = perm_idx[seq_u[k + 4]]
            v5 = perm_idx[seq_u[k + 5]]
            v6 = perm_idx[seq_u[k + 6]]
            v7 = perm_idx[seq_u[k + 7]]
            b0 = (v0 << 3) | (v1 >> 2)
            b1 = ((v1 & 3) << 6) | (v2 << 1) | (v3 >> 4)
            b2 = ((v3 & 15) << 4) | (v4 >> 1)
            b3 = ((v4 & 1) << 7) | (v5 << 2) | (v6 >> 3)
            b4 = ((v6 & 7) << 5) | v7
            for b in (b0, b1, b2, b3, b4):
                raw_bytes.append(b)
                if 32 <= b <= 126 or b in (9, 10, 13):
                    pr_cnt += 1
        n_raw = len(raw_bytes)
        pr = pr_cnt / n_raw
        racha = gsmg_oracle.racha_imprimible(raw_bytes) / n_raw
        return pr + 0.5 * racha

    best_sc = -999.0
    best_perm = list(range(32))
    m = 32

    for _ in range(restarts):
        perm = list(range(32))
        rng.shuffle(perm)
        cur_sc = eval_b32(perm)
        t_start, t_end = 0.15, 0.005
        for step in range(steps):
            temp = t_start * ((t_end / t_start) ** (step / steps))
            i = rng.randrange(u)
            j = rng.randrange(m)
            while j == i:
                j = rng.randrange(m)
            perm[i], perm[j] = perm[j], perm[i]
            n_sc = eval_b32(perm)
            delta = n_sc - cur_sc
            if delta >= 0 or rng.random() < math.exp(delta / temp):
                cur_sc = n_sc
                if n_sc > best_sc:
                    best_sc = n_sc
                    best_perm = list(perm)
            else:
                perm[i], perm[j] = perm[j], perm[i]

    best_b32 = "".join(b32_alpha[best_perm[idx]] for idx in seq_u)
    best_raw = base64.b32decode(best_b32, casefold=False)
    return best_sc, best_b32, best_raw


def sa_hex(toks: list[int], quads: dict, q_floor: float, bigrams: dict, bi_floor: float,
           restarts: int = 8, steps: int = 2500, seed: int = SEED + 99):
    """Recocido simulado a hex (0-9a-f): inyectivo si U<=16, o homofonico mod 16 si U>16."""
    hex_alpha = "0123456789abcdef"
    rng = random.Random(seed)
    uniq = sorted(set(toks))
    u = len(uniq)
    tok_to_u = {t: i for i, t in enumerate(uniq)}
    seq_u = [tok_to_u[t] for t in toks]
    seq_len = (len(seq_u) // 2) * 2
    seq_u = seq_u[:seq_len]

    def eval_hex(assign):
        pr_cnt = 0
        raw_bytes = bytearray()
        for k in range(0, seq_len, 2):
            b = (assign[seq_u[k]] << 4) | assign[seq_u[k + 1]]
            raw_bytes.append(b)
            if 32 <= b <= 126 or b in (9, 10, 13):
                pr_cnt += 1
        n_raw = len(raw_bytes)
        pr = pr_cnt / n_raw
        racha = gsmg_oracle.racha_imprimible(raw_bytes) / n_raw
        return pr + 0.5 * racha

    best_sc = -999.0
    best_assign = [0] * max(16, u)
    mode_desc = "injective" if u <= 16 else "homophonic_mod16"

    for _ in range(restarts):
        if u <= 16:
            assign = list(range(16))
            rng.shuffle(assign)
        else:
            assign = [rng.randrange(16) for _ in range(u)]
        cur_sc = eval_hex(assign)
        t_start, t_end = 0.15, 0.005
        for step in range(steps):
            temp = t_start * ((t_end / t_start) ** (step / steps))
            if u <= 16:
                i = rng.randrange(u)
                j = rng.randrange(16)
                while j == i:
                    j = rng.randrange(16)
                assign[i], assign[j] = assign[j], assign[i]
                n_sc = eval_hex(assign)
                delta = n_sc - cur_sc
                if delta >= 0 or rng.random() < math.exp(delta / temp):
                    cur_sc = n_sc
                    if n_sc > best_sc:
                        best_sc = n_sc
                        best_assign = list(assign)
                else:
                    assign[i], assign[j] = assign[j], assign[i]
            else:
                i = rng.randrange(u)
                old = assign[i]
                assign[i] = rng.randrange(16)
                n_sc = eval_hex(assign)
                delta = n_sc - cur_sc
                if delta >= 0 or rng.random() < math.exp(delta / temp):
                    cur_sc = n_sc
                    if n_sc > best_sc:
                        best_sc = n_sc
                        best_assign = list(assign)
                else:
                    assign[i] = old

    best_hx = "".join(hex_alpha[best_assign[idx]] for idx in seq_u)
    best_raw = bytes.fromhex(best_hx)
    return mode_desc, best_sc, best_hx, best_raw


# ==============================================================================
# 6. MAPEOS ALGEBRAICOS DEL TABLERO 25 (POLYBIUS 5x5 & STRADDLING 7+9+9)
# ==============================================================================

def build_keyword_alphabet25(kw: str, omit: str = "J") -> str:
    base25 = [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if c != omit]
    seen = []
    for ch in kw.upper():
        if ch == "J" and omit == "J":
            ch = "I"
        if ch in base25 and ch not in seen:
            seen.append(ch)
    for ch in base25:
        if ch not in seen:
            seen.append(ch)
    return "".join(seen)


def grid_orders_5x5():
    """Devuelve indices 0..24 ordenados segun distintos recorridos sobre una matriz 5x5."""
    # Row by row
    row_major = [r * 5 + c for r in range(5) for c in range(5)]
    # Col by col
    col_major = [r * 5 + c for c in range(5) for r in range(5)]
    # Boustrophedon (serpentina por filas)
    snake = [r * 5 + (c if r % 2 == 0 else 4 - c) for r in range(5) for c in range(5)]

    # Espiral horaria hacia adentro (CW inward)
    def spiral_indices(ccw: bool):
        mat = [[r * 5 + c for c in range(5)] for r in range(5)]
        res = []
        top, bot, left, right = 0, 4, 0, 4
        while top <= bot and left <= right:
            if not ccw:
                for c in range(left, right + 1):
                    res.append(mat[top][c])
                top += 1
                for r in range(top, bot + 1):
                    res.append(mat[r][right])
                right -= 1
                if top <= bot:
                    for c in range(right, left - 1, -1):
                        res.append(mat[bot][c])
                    bot -= 1
                if left <= right:
                    for r in range(bot, top - 1, -1):
                        res.append(mat[r][left])
                    left += 1
            else:
                for r in range(top, bot + 1):
                    res.append(mat[r][left])
                left += 1
                for c in range(left, right + 1):
                    res.append(mat[bot][c])
                bot -= 1
                if left <= right:
                    for r in range(bot, top - 1, -1):
                        res.append(mat[r][right])
                    right -= 1
                if top <= bot:
                    for c in range(right, left - 1, -1):
                        res.append(mat[top][c])
                    top += 1
        return res

    return {
        "row": row_major,
        "col": col_major,
        "snake": snake,
        "spiral_cw": spiral_indices(ccw=False),
        "spiral_ccw": spiral_indices(ccw=True),
    }


def generate_algebraic_mappings(faed: str, dbbi: str, quads: dict, q_floor: float, bigrams: dict, bi_floor: float):
    """Genera todos los mapeos algebraicos 5x5 y straddling 7+9+9 para ('e','g') y evalua score."""
    keywords = [
        "SHABEF",
        "SALPHASEION",
        "COSMICDUALITY",
        "FUBCDORALETHI",
        "MATRIXSUMLIST",
        "JACQUEFRESCO",
        "CAUSALITY",
        "YOUWON",
        "FUBCDORALETHINGKYMVPSJQZXW",
        "THEMATRIXHASYOU",
        "LASTWORDSBEFOREARCHICHOICE",
        "THISPASSWORD",
        "YELLOWBLUEPRIMES",
        "YINYANG",
        "FOLLOWTHEWHITERABBIT",
        "THESEEDISPLANTED",
        "FOURFIRSTHINTISYOURLASTCOMMAND",
        "ESTONIA",
        "ANSTOO",
        "HEISENBERG",
        "HALFINNEY",
        "ATONE",
    ]

    non_esc = [c for c in ALPHA9 if c not in ("e", "g")]  # a,b,c,d,f,h,i (7)
    # Ordenes de tokens para tablero 25 (7 + 9 + 9)
    tok_orders = {
        "eg_lex": (
            non_esc
            + ["e" + c for c in ALPHA9]
            + ["g" + c for c in ALPHA9]
        ),
        "ge_lex": (
            non_esc
            + ["g" + c for c in ALPHA9]
            + ["e" + c for c in ALPHA9]
        ),
        "eg_sep_self": (
            non_esc
            + ["e" + c for c in non_esc]
            + ["g" + c for c in non_esc]
            + ["ee", "eg", "ge", "gg"]
        ),
        "suff_eg_lex": (
            non_esc
            + [c + "e" for c in ALPHA9]
            + [c + "g" for c in ALPHA9]
        ),
        "suff_ge_lex": (
            non_esc
            + [c + "g" for c in ALPHA9]
            + [c + "e" for c in ALPHA9]
        ),
    }

    # Tokenizar faed, faed[:538], dbbi, dbbi+faed con ('e','g') en L2R y R2L
    streams = {}
    for s_name, s_val in (("faed", faed), ("faed538", faed[:538]), ("dbbi", dbbi), ("dbbi_faed", dbbi + faed)):
        arr = encode_seq(s_val)
        res = tokenize_pair_all_modes(arr, CHAR_TO_INT["e"], CHAR_TO_INT["g"])
        streams[(s_name, "L2R")] = [tok_id_to_str(t) for t in res["M1_L2R_prefix_allow"][0]]
        streams[(s_name, "R2L")] = [tok_id_to_str(t) for t in res["M3_R2L_suffix_allow"][0]]

    # Frecuencias de faed L2R / R2L para ordenar fila 0 por frecuencia
    cnt_l2r_direct = [c for c, _ in Counter([t for t in streams[("faed", "L2R")] if len(t) == 1]).most_common()]
    for c in non_esc:
        if c not in cnt_l2r_direct:
            cnt_l2r_direct.append(c)

    orders_5x5 = grid_orders_5x5()
    candidates = {}  # pt -> meta
    scored_list = []

    for kw in keywords:
        for omit in ("J", "Q", "Z"):
            alpha25 = build_keyword_alphabet25(kw, omit=omit)
            for layout_name, perm_idx in orders_5x5.items():
                board25 = [alpha25[idx] for idx in perm_idx]
                for t_name, t_list in tok_orders.items():
                    mp = {tok: ch for tok, ch in zip(t_list, board25)}
                    direction = "R2L" if t_name.startswith("suff_") else "L2R"
                    for s_name in ("faed", "faed538", "dbbi", "dbbi_faed"):
                        toks = streams[(s_name, direction)]
                        dec = "".join(mp.get(t, "") for t in toks)
                        if not dec:
                            continue
                        sc = score_english(dec, quads, q_floor, bigrams, bi_floor)
                        meta = f"5x5:{kw}:omit{omit}:{layout_name}:{t_name}:{s_name}"
                        if dec not in candidates:
                            candidates[dec] = meta
                            scored_list.append((sc, meta, dec))

            # Tambien Straddling Checkerboard clasico: Fila 0 = top7, Filas 1 y 2 = 18 letras restantes
            for top_mode in ("kw7", "estonia7"):
                top7 = list(alpha25[:7]) if top_mode == "kw7" else list("ESTONIA")
                rest18 = [c for c in alpha25 if c not in top7]
                if len(rest18) != 18:
                    continue
                for dir_mode, tok_dir, r1_ch, r2_ch in (
                    ("L2R_eg", "L2R", "e", "g"),
                    ("L2R_ge", "L2R", "g", "e"),
                    ("R2L_eg", "R2L", "e", "g"),
                    ("R2L_ge", "R2L", "g", "e"),
                ):
                    for d_ord_name, d_ord in (("lex", non_esc), ("freq", cnt_l2r_direct)):
                        mp = {tok: ch for tok, ch in zip(d_ord, top7)}
                        if dir_mode.startswith("L2R"):
                            r1_toks = [r1_ch + c for c in ALPHA9]
                            r2_toks = [r2_ch + c for c in ALPHA9]
                        else:
                            r1_toks = [c + r1_ch for c in ALPHA9]
                            r2_toks = [c + r2_ch for c in ALPHA9]
                        for tok, ch in zip(r1_toks + r2_toks, rest18):
                            mp[tok] = ch
                        for s_name in ("faed", "faed538", "dbbi", "dbbi_faed"):
                            toks = streams[(s_name, tok_dir)]
                            dec = "".join(mp.get(t, "") for t in toks)
                            sc = score_english(dec, quads, q_floor, bigrams, bi_floor)
                            meta = f"SC:{kw}:omit{omit}:{top_mode}:{dir_mode}:{d_ord_name}:{s_name}"
                            if dec not in candidates:
                                candidates[dec] = meta
                                scored_list.append((sc, meta, dec))

    scored_list.sort(key=lambda x: x[0], reverse=True)
    return scored_list, candidates


# ==============================================================================
# 7. EVALUADOR PARALELO DE ORACULO (AES + SECP256K1)
# ==============================================================================

_W_LOCKS = None


def _init_oracle_worker():
    global _W_LOCKS
    _W_LOCKS = {}
    for fn in TARGET_LOCK_FILES:
        with open(os.path.join(BASE_DIR, fn), "rb") as f:
            _W_LOCKS[fn] = base64.b64decode(b"".join(f.read().split()))


_SECP_N_BYTES = gsmg_oracle.SECP_N.to_bytes(32, "big")
_ZERO_32 = b"\x00" * 32


def _check_secp_fast(k_bytes: bytes):
    if len(k_bytes) != 32 or k_bytes == _ZERO_32 or k_bytes >= _SECP_N_BYTES:
        return False, None
    try:
        pk = coincurve.PublicKey.from_valid_secret(k_bytes)
        if gsmg_oracle.pubkey_to_hash160(pk.format(compressed=False)) in (gsmg_oracle.HASH160_HALF, gsmg_oracle.HASH160_LUCY):
            return gsmg_oracle.check_secp256k1_privkey(k_bytes)
        if gsmg_oracle.pubkey_to_hash160(pk.format(compressed=True)) in (gsmg_oracle.HASH160_HALF, gsmg_oracle.HASH160_LUCY):
            return gsmg_oracle.check_secp256k1_privkey(k_bytes)
    except Exception:
        pass
    return False, None


def _fast_eval_aes(ct_raw: bytes, pw: bytes):
    salt = ct_raw[8:16]
    key, iv = gsmg_oracle.openssl_kdf(pw, salt, md="sha256")
    pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_raw[16:], key, iv)
    pt_unpadded = gsmg_oracle.unpad_pkcs7(pt_nopad)
    if pt_unpadded and len(pt_unpadded) >= 32:
        for off in range(len(pt_unpadded) - 31):
            ok, _ = _check_secp_fast(pt_unpadded[off:off+32])
            if ok:
                return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
    elif not pt_unpadded and len(pt_nopad) >= 32:
        offsets = [0, len(pt_nopad) - 32] if len(pt_nopad) > 64 else range(len(pt_nopad) - 31)
        for off in set(offsets):
            ok, _ = _check_secp_fast(pt_nopad[off:off+32])
            if ok:
                return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")

    if pt_unpadded is not None:
        if gsmg_oracle.racha_imprimible(pt_unpadded) >= 24:
            return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
    if gsmg_oracle.racha_imprimible(pt_nopad) >= 24:
        return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
    target_p = pt_unpadded if pt_unpadded else pt_nopad
    for enc_name in ("cp037", "cp500"):
        eb = target_p.decode(enc_name, errors="ignore").encode("latin1")
        if gsmg_oracle.racha_imprimible(eb) >= 24:
            return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
    if pt_unpadded is not None and len(pt_unpadded) >= 32:
        ent = gsmg_oracle.entropia_shannon(pt_unpadded)
        if ent < min(6.8, math.log2(len(pt_unpadded)) - 0.8):
            return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
    return None


def _oracle_worker(batch):
    aes_cnt = 0
    secp_cnt = 0
    hits = []
    for label, cand in batch:
        if isinstance(cand, bytes):
            raw_b = cand
        else:
            raw_b = cand.encode("utf-8", errors="ignore")
        h_dig = hashlib.sha256(raw_b).digest()
        h_hex = h_dig.hex().encode("ascii")

        secp_cnt += 1
        ok, w = _check_secp_fast(h_dig)
        if ok:
            hits.append((label, "secp256k1_sha256", cand, w))

        if len(raw_b) >= 32:
            secp_cnt += 1
            for off in range(len(raw_b) - 31):
                ok_w, w_w = _check_secp_fast(raw_b[off:off+32])
                if ok_w:
                    hits.append((label, "secp256k1_window", cand, {"offset": off, "wallet": w_w}))
                    break

        if isinstance(cand, str) and len(cand) == 64 and all(c in "0123456789abcdefABCDEF" for c in cand):
            secp_cnt += 1
            ok2, w2 = _check_secp_fast(bytes.fromhex(cand))
            if ok2:
                hits.append((label, "secp256k1_hex64", cand, w2))

        for fn, ct in _W_LOCKS.items():
            for pw_mode, pw in (("raw", raw_b), ("sha256hex", h_hex)):
                aes_cnt += 1
                res = _fast_eval_aes(ct, pw)
                if res is not None:
                    hits.append((label, f"AES:{fn}:{pw_mode}", cand, res))
    return aes_cnt, secp_cnt, hits


def evaluate_candidates_oracle(cand_items: list[tuple[str, str | bytes]]):
    """Deduplica y evalua todos los candidatos en los 3 candados AES + secp256k1."""
    dedup = []
    seen = set()
    for label, cand in cand_items:
        key = cand if isinstance(cand, bytes) else cand.encode("utf-8", errors="ignore")
        if not key or key in seen:
            continue
        seen.add(key)
        dedup.append((label, cand))

    n_workers = min(12, max(1, (os.cpu_count() or 4) - 2))
    batch_size = max(1, (len(dedup) + n_workers - 1) // n_workers)
    batches = [dedup[i:i + batch_size] for i in range(0, len(dedup), batch_size)]

    tot_aes = 0
    tot_secp = 0
    all_hits = []
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_oracle_worker) as ex:
        for aes_c, secp_c, h in ex.map(_oracle_worker, batches):
            tot_aes += aes_c
            tot_secp += secp_c
            all_hits.extend(h)
    elapsed = time.perf_counter() - t0
    log(
        f"\n=== 7. EVALUACION EN ORACULO (gsmg_oracle.py) ===\n"
        f"Candidatos unicos={len(dedup)} | Evaluaciones AES={tot_aes} | "
        f"Checks secp256k1={tot_secp} | Hits={len(all_hits)} | Tiempo={elapsed:.2f}s"
    )
    for h in all_hits:
        log(f"  [HIT] {h}")
    return len(dedup), tot_aes, tot_secp, all_hits


# ==============================================================================
# MAIN
# ==============================================================================

def print_top_tables(enriched_faed: list[dict], enriched_dbbi: list[dict], obs_538: list[dict], obs_661: list[dict]):
    log("\n=== 2 & 3. BARRIDO EXHAUSTIVO 36x4=144 Y CONTROLES NULOS (1.000 PERMUTACIONES) ===")
    log("Modos:")
    log("  M1_L2R_prefix_allow : prefijo p+x izq->der, permite auto-pares (tablero <=25)")
    log("  M2_L2R_prefix_noself: prefijo p+x izq->der, separa/filtra auto-pares (tablero <=21)")
    log("  M3_R2L_suffix_allow : sufijo x+p der->izq, permite auto-pares (tablero <=25)")
    log("  M4_R2L_suffix_noself: sufijo x+p der->izq, separa/filtra auto-pares (tablero <=21)")

    # Top 10 por IC en faed
    top_ic = sorted(enriched_faed, key=lambda r: r["IC"], reverse=True)[:10]
    log("\n--- TOP 10 DE 144 CONFIGURACIONES POR IC EN faed (570 chars) ---")
    log("Rank | Pair | Mode                 |   N |  U | R |     IC |    mu_IC |    z_IC | p_IC_ind | p_IC_max |     H2 |    z_H2 | bi_rep | tri_rep")
    for idx, r in enumerate(top_ic, 1):
        log(
            f"{idx:4d} | {r['pair']:4s} | {r['mode']:20s} | {r['N']:3d} | {r['U']:2d} | {r['res']:1d} | "
            f"{r['IC']:.4f} | {r['mu_IC']:.6f} | {r['z_IC']:+7.3f} | {r['p_IC_ind']:8.4f} | {r['p_IC_max']:8.4f} | "
            f"{r['H2']:.4f} | {r['z_H2']:+7.3f} | {r['bi_rep']:.4f} | {r['tri_rep']:.4f}"
        )

    # Top 10 por menor H2 = H(X_t|X_{t-1}) en faed
    top_h2 = sorted(enriched_faed, key=lambda r: r["H2"])[:10]
    log("\n--- TOP 10 DE 144 CONFIGURACIONES POR MENOR H(X_t|X_{t-1}) EN faed (570 chars) ---")
    log("Rank | Pair | Mode                 |   N |  U | R |     H2 |    mu_H2 |    z_H2 | p_H2_ind | p_H2_max |     IC |    z_IC | bi_rep | tri_rep")
    for idx, r in enumerate(top_h2, 1):
        log(
            f"{idx:4d} | {r['pair']:4s} | {r['mode']:20s} | {r['N']:3d} | {r['U']:2d} | {r['res']:1d} | "
            f"{r['H2']:.4f} | {r['mu_H2']:.6f} | {r['z_H2']:+7.3f} | {r['p_H2_ind']:8.4f} | {r['p_H2_max']:8.4f} | "
            f"{r['IC']:.4f} | {r['z_IC']:+7.3f} | {r['bi_rep']:.4f} | {r['tri_rep']:.4f}"
        )

    # Top 10 por |z_IC| y |z_H2| en faed y en dbbi
    top_zic = sorted(enriched_faed, key=lambda r: abs(r["z_IC"]), reverse=True)[:10]
    log("\n--- TOP 10 POR |z_IC| EN faed (570 chars) ---")
    for idx, r in enumerate(top_zic, 1):
        log(
            f"{idx:4d} | {r['pair']:4s} | {r['mode']:20s} | N={r['N']:3d} | IC={r['IC']:.5f} (mu={r['mu_IC']:.5f}) | "
            f"z_IC={r['z_IC']:+6.3f} | p_ind={r['p_IC_2s']:.4f} | p_max2s={r['p_IC_max2s']:.4f}"
        )

    top_zh2 = sorted(enriched_faed, key=lambda r: abs(r["z_H2"]), reverse=True)[:10]
    log("\n--- TOP 10 POR |z_H2| EN faed (570 chars) ---")
    for idx, r in enumerate(top_zh2, 1):
        log(
            f"{idx:4d} | {r['pair']:4s} | {r['mode']:20s} | N={r['N']:3d} | H2={r['H2']:.5f} (mu={r['mu_H2']:.5f}) | "
            f"z_H2={r['z_H2']:+6.3f} | p_ind={r['p_H2_2s']:.4f} | p_max2s={r['p_H2_max2s']:.4f}"
        )

    # Anomalias > 3.5 sigma en faed y dbbi
    anom_faed = [r for r in enriched_faed if abs(r["z_IC"]) > 3.5 or abs(r["z_H2"]) > 3.5]
    anom_dbbi = [r for r in enriched_dbbi if abs(r["z_IC"]) > 3.5 or abs(r["z_H2"]) > 3.5]
    log(f"\n--- ANOMALIAS > 3.5 sigma: faed={len(anom_faed)}, dbbi={len(anom_dbbi)} ---")
    for r in anom_faed:
        log(f"  [faed >3.5s] {r['pair']} {r['mode']}: z_IC={r['z_IC']:+.3f} (p_max2s={r['p_IC_max2s']:.4f}), z_H2={r['z_H2']:+.3f} (p_max2s={r['p_H2_max2s']:.4f})")
    for r in anom_dbbi:
        log(f"  [dbbi >3.5s] {r['pair']} {r['mode']}: z_IC={r['z_IC']:+.3f} (p_max2s={r['p_IC_max2s']:.4f}), z_H2={r['z_H2']:+.3f} (p_max2s={r['p_H2_max2s']:.4f})")

    # Top 5 dbbi por IC y H2
    log("\n--- TOP 5 EN dbbi (91 chars) POR IC Y POR MENOR H2 ---")
    for idx, r in enumerate(sorted(enriched_dbbi, key=lambda r: r["IC"], reverse=True)[:5], 1):
        log(f"  IC#{idx}: {r['pair']} {r['mode']:20s} N={r['N']:2d} U={r['U']:2d} IC={r['IC']:.5f} z_IC={r['z_IC']:+.3f} p_max={r['p_IC_max']:.4f}")
    for idx, r in enumerate(sorted(enriched_dbbi, key=lambda r: r["H2"])[:5], 1):
        log(f"  H2#{idx}: {r['pair']} {r['mode']:20s} N={r['N']:2d} U={r['U']:2d} H2={r['H2']:.5f} z_H2={r['z_H2']:+.3f} p_max={r['p_H2_max']:.4f}")

    # Reporte especifico de ('e','g') en los 4 datasets
    log("\n--- RESULTADOS EXACTOS DE ('e','g') EN LOS 4 CONJUNTOS ---")
    for label, rows in (("faed (570)", enriched_faed), ("dbbi (91)", enriched_dbbi), ("faed[:538] (538)", obs_538), ("dbbi+faed (661)", obs_661)):
        log(f"  [{label}]")
        for r in rows:
            if r["pair"] == "eg":
                if "z_IC" in r:
                    log(
                        f"    {r['mode']:20s}: N={r['N']:3d} (mu={r['mu_N']:.1f}) U={r['U']:2d} res={r['res']} self={r['n_self']:2d} | "
                        f"IC={r['IC']:.5f} (mu={r['mu_IC']:.5f}, z={r['z_IC']:+.3f}, p_ind={r['p_IC_ind']:.4f}, p_max={r['p_IC_max']:.4f}) | "
                        f"H2={r['H2']:.5f} (mu={r['mu_H2']:.5f}, z={r['z_H2']:+.3f}, p_ind={r['p_H2_ind']:.4f}, p_max={r['p_H2_max']:.4f}) | "
                        f"bi_rep={r['bi_rep']:.4f} tri_rep={r['tri_rep']:.4f}"
                    )
                else:
                    log(
                        f"    {r['mode']:20s}: N={r['N']:3d} U={r['U']:2d} res={r['res']} self={r['n_self']:2d} | "
                        f"IC={r['IC']:.5f} | H2={r['H2']:.5f} | bi_rep={r['bi_rep']:.4f} tri_rep={r['tri_rep']:.4f}"
                    )

    # Verificar tamano minimo de alfabeto U en las 144 configs de faed
    min_u_row = min(enriched_faed, key=lambda r: r["U"])
    u_le_16 = [r for r in enriched_faed if r["U"] <= 16]
    log(f"\n[Info U en faed] Minimo U={min_u_row['U']} ({min_u_row['pair']} {min_u_row['mode']}); configs con U<=16: {len(u_le_16)}")


_SA_SCORERS = None


def _init_sa_worker(quads, q_floor, bigrams, bi_floor):
    global _SA_SCORERS
    _SA_SCORERS = (quads, q_floor, bigrams, bi_floor)


def _sa_worker(args):
    name, toks, seed_val = args
    quads, q_floor, bigrams, bi_floor = _SA_SCORERS
    u_cnt = len(set(toks))
    logs = []
    cands = []
    for omit in ("J", "Z"):
        alpha25 = "".join(c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if c != omit)
        sc_eng, pt_eng = sa_english(toks, alpha25, quads, q_floor, bigrams, bi_floor, restarts=16, steps=8000, seed=seed_val + ord(omit))
        logs.append(f"  [SA English omit {omit}] {name:20s} (N={len(toks)}, U={u_cnt}): sc={sc_eng:.4f} | pt[:70]={pt_eng[:70]} | pt[-32:]={pt_eng[-32:]}")
        cands.append((f"SA_eng_{name}_{omit}", pt_eng))
        cands.append((f"SA_eng_{name}_{omit}_low", pt_eng.lower()))
        cands.append((f"SA_eng_{name}_{omit}_tail32", pt_eng[-32:]))

    sc_b32, s_b32, raw_b32 = sa_base32(toks, quads, q_floor, bigrams, bi_floor, restarts=8, steps=2500, seed=seed_val + 300)
    pr_b32 = (sum(1 for b in raw_b32 if 32 <= b <= 126) / len(raw_b32)) if raw_b32 else 0.0
    logs.append(f"  [SA Base32]         {name:20s}: sc={sc_b32:.4f} (printable={pr_b32:.3f}) | b32[:40]={s_b32[:40]} | raw[:40]={raw_b32[:40]!r}")
    if s_b32:
        cands.append((f"SA_b32_{name}", s_b32))
    if raw_b32:
        cands.append((f"SA_b32_raw_{name}", raw_b32))

    hx_mode, sc_hx, s_hx, raw_hx = sa_hex(toks, quads, q_floor, bigrams, bi_floor, restarts=8, steps=2500, seed=seed_val + 500)
    pr_hx = (sum(1 for b in raw_hx if 32 <= b <= 126) / len(raw_hx)) if raw_hx else 0.0
    logs.append(f"  [SA Hex ({hx_mode:16s})] {name:20s}: sc={sc_hx:.4f} (printable={pr_hx:.3f}) | hex[:40]={s_hx[:40]} | raw[:40]={raw_hx[:40]!r}")
    if s_hx:
        cands.append((f"SA_hex_{name}", s_hx))
    if raw_hx:
        cands.append((f"SA_hex_raw_{name}", raw_hx))
    return logs, cands


def run_sa_parallel(sa_targets, quads, q_floor, bigrams, bi_floor):
    tasks = [
        (name, toks, SEED + idx * 1000)
        for idx, (name, toks) in enumerate(sa_targets)
    ]
    n_workers = min(len(tasks), max(1, (os.cpu_count() or 4) - 2))
    out_cands = []
    with ProcessPoolExecutor(
        max_workers=n_workers,
        initializer=_init_sa_worker,
        initargs=(quads, q_floor, bigrams, bi_floor),
    ) as ex:
        for logs, cands in ex.map(_sa_worker, tasks):
            for l in logs:
                log(l)
            out_cands.extend(cands)
    return out_cands


def main():
    t_all = time.perf_counter()
    verify_positive_controls()
    dbbi, faed = load_and_verify_blocks()

    obs_faed = eval_all_144(faed)
    obs_dbbi = eval_all_144(dbbi)
    obs_538 = eval_all_144(faed[:538])
    obs_661 = eval_all_144(dbbi + faed)

    enriched_faed = run_null_permutations(faed, obs_faed, "faed_570", N_PERM, SEED)
    enriched_dbbi = run_null_permutations(dbbi, obs_dbbi, "dbbi_91", N_PERM, SEED + 50000)

    print_top_tables(enriched_faed, enriched_dbbi, obs_538, obs_661)

    # 4A. Isomorfismos
    iso_cands = search_isomorphisms(faed)

    # 4B. Recocido simulado (Ingles, Base32, Hex)
    quads, q_floor, bigrams, bi_floor = load_scorers()
    log("\n=== 4B. SIMULATED ANNEALING / HILL-CLIMBING SOBRE ('e','g') ===")
    arr_faed = encode_seq(faed)
    arr_538 = encode_seq(faed[:538])
    eg_faed = tokenize_pair_all_modes(arr_faed, CHAR_TO_INT["e"], CHAR_TO_INT["g"])
    eg_538 = tokenize_pair_all_modes(arr_538, CHAR_TO_INT["e"], CHAR_TO_INT["g"])

    oracle_cands = []
    for w in iso_cands:
        oracle_cands.append(("iso", w))

    sa_targets = [
        ("faed_M1_L2R_allow", eg_faed["M1_L2R_prefix_allow"][0]),
        ("faed_M2_L2R_noself", eg_faed["M2_L2R_prefix_noself"][0]),
        ("faed_M3_R2L_allow", eg_faed["M3_R2L_suffix_allow"][0]),
        ("faed_M4_R2L_noself", eg_faed["M4_R2L_suffix_noself"][0]),
        ("faed538_M1_L2R_allow", eg_538["M1_L2R_prefix_allow"][0]),
        ("faed538_M3_R2L_allow", eg_538["M3_R2L_suffix_allow"][0]),
    ]
    oracle_cands.extend(run_sa_parallel(sa_targets, quads, q_floor, bigrams, bi_floor))

    # 4C. Mapeos algebraicos del tablero 25 (5x5 Polybius y Straddling 7+9+9)
    log("\n=== 4C. MAPEOS ALGEBRAICOS DEL TABLERO 25 (5x5 Y STRADDLING) ===")
    scored_alg, alg_cands = generate_algebraic_mappings(faed, dbbi, quads, q_floor, bigrams, bi_floor)
    log(f"Total mapeos algebraicos unicos generados: {len(alg_cands)}")
    log("Top 10 mapeos algebraicos por score de tetragramas ingleses:")
    for idx, (sc, meta, dec) in enumerate(scored_alg[:10], 1):
        log(f"  #{idx:2d}: sc={sc:.4f} | {meta} | {dec[:64]} ... {dec[-24:]}")

    for dec, meta in alg_cands.items():
        oracle_cands.append((meta, dec))
        oracle_cands.append((meta + ":low", dec.lower()))
        if len(dec) >= 32:
            oracle_cands.append((meta + ":tail32", dec[-32:]))
            oracle_cands.append((meta + ":tail32low", dec[-32:].lower()))

    # Evaluacion final en gsmg_oracle.py
    evaluate_candidates_oracle(oracle_cands)
    log(f"\n[FIN] Tiempo total de ejecucion: {time.perf_counter() - t_all:.2f}s")


if __name__ == "__main__":
    main()
