#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Auditoria matematica de inversiones de M91, dominio VIC149, particion 45+46
y acoplamiento inverso con dbbi (91) y faed (570).
"""

import os
import sys
import json
import math
import time
import base64
import hashlib
import re
from collections import Counter
import numpy as np
import ecdsa

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import gsmg_oracle

# ---------------------------------------------------------------------------
# 0. UTILIDADES BASICAS
# ---------------------------------------------------------------------------

def load_b64_ct(filename: str) -> bytes:
    with open(os.path.join(BASE_DIR, filename), "rb") as f:
        return base64.b64decode(b"".join(f.read().split()))


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def build_vic_maps(board: str):
    """
    Construye mapas de codificacion y decodificacion VIC para tablero de 28 celdas
    con digitos de escape '1' y '4'.
    Fila 0 (8 celdas): columnas 0, 2, 3, 5, 6, 7, 8, 9
    Fila 1 (10 celdas): prefijo '1' + 0..9
    Fila 4 (10 celdas): prefijo '4' + 0..9
    """
    assert len(board) == 28, f"Tablero debe tener 28 simbolos, tiene {len(board)}"
    row0_cols = ["0", "2", "3", "5", "6", "7", "8", "9"]
    dec = {}
    enc = {}
    for idx, col in enumerate(row0_cols):
        ch = board[idx]
        dec[col] = ch
        if ch not in enc:
            enc[ch] = col
    for idx in range(10):
        code = "1" + str(idx)
        ch = board[8 + idx]
        dec[code] = ch
        if ch not in enc:
            enc[ch] = code
    for idx in range(10):
        code = "4" + str(idx)
        ch = board[18 + idx]
        dec[code] = ch
        if ch not in enc:
            enc[ch] = code
    return dec, enc


def vic_decode_l2r(digits: str, dec_map: dict, escapes=("1", "4")):
    out = []
    i = 0
    n = len(digits)
    trailing = None
    while i < n:
        d = digits[i]
        if d in escapes:
            if i + 1 < n:
                code = digits[i : i + 2]
                out.append(dec_map.get(code, f"[{code}]"))
                i += 2
            else:
                trailing = d
                out.append(f"[{d}?]")
                i += 1
        else:
            out.append(dec_map.get(d, f"[{d}]"))
            i += 1
    return "".join(out), trailing


def vic_decode_r2l(digits: str, dec_map: dict, escapes=("1", "4")):
    """
    Decodifica una cadena de digitos recorriendo de derecha a izquierda (R2L).
    Retorna dos variantes de orientacion de par:
      - r2l_prefix_first: d[i] es prefijo, par = d[i] + d[i-1]
      - r2l_pair_order:   d[i] es prefijo, par = d[i-1] + d[i]
    Y para cada una, tanto en orden de lectura como invertida al final.
    """
    results = {}
    for mode in ("prefix_first", "pair_order"):
        out = []
        i = len(digits) - 1
        trailing = None
        while i >= 0:
            d = digits[i]
            if d in escapes:
                if i - 1 >= 0:
                    code = (d + digits[i - 1]) if mode == "prefix_first" else (digits[i - 1] + d)
                    out.append(dec_map.get(code, f"[{code}]"))
                    i -= 2
                else:
                    trailing = d
                    out.append(f"[{d}?]")
                    i -= 1
            else:
                out.append(dec_map.get(d, f"[{d}]"))
                i -= 1
        s = "".join(out)
        results[f"{mode}_scan"] = (s, trailing)
        results[f"{mode}_rev"] = (s[::-1], trailing)
    return results


def vic_encode(text: str, enc_map: dict) -> str:
    return "".join(enc_map[ch] for ch in text)


# ---------------------------------------------------------------------------
# 1. CONTROLES POSITIVOS Y VERIFICACION DE ARTEFACTOS
# ---------------------------------------------------------------------------

def run_positive_controls():
    print("=" * 72)
    print("1. CONTROLES POSITIVOS DE gsmg_oracle.py Y VERIFICACION DE FUENTES")
    print("=" * 72)

    # Control Fase 2
    ct_p2 = load_b64_ct("ct_phase2.txt")
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode()
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2)
    assert res_p2 and res_p2["valido"] and res_p2["accepted"] and res_p2["tipo"] == "ASCII_TEXT"
    print(f"[OK] Control Fase 2: {res_p2['tipo']} racha={res_p2['racha']}")

    # Control Fase 3.2
    ct_p32 = load_b64_ct("ct_phase32.txt")
    pw_p32_str = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    pw_p32 = hashlib.sha256(pw_p32_str.encode()).hexdigest().encode()
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, pw_p32)
    assert res_p32 and res_p32["valido"] and res_p32["accepted"] and res_p32["tipo"] == "ASCII_TEXT"
    pt_p32 = res_p32["pt"].decode("latin1")
    print(f"[OK] Control Fase 3.2: {res_p32['tipo']} racha={res_p32['racha']} len={len(pt_p32)}")

    # Control secp256k1 (generador k=1 contra hash160 conocido de 1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMH)
    sk_g = ecdsa.SigningKey.from_secret_exponent(1, curve=ecdsa.SECP256k1)
    vk_g = sk_g.verifying_key
    x_g = vk_g.pubkey.point.x()
    y_g = vk_g.pubkey.point.y()
    prefix_g = b"\x02" if (y_g % 2 == 0) else b"\x03"
    pub_g_comp = prefix_g + x_g.to_bytes(32, "big")
    h160_g = gsmg_oracle.pubkey_to_hash160(pub_g_comp)
    assert h160_g == bytes.fromhex("751e76e8199196d454941c45d1b3a323f1433bd6")
    assert gsmg_oracle.check_secp256k1_matches(b"\x00" * 31 + b"\x01") is None
    print(f"[OK] Control secp256k1: pubkey_to_hash160(G_comp) == {h160_g.hex()}, check_secp256k1_matches activo")

    # Extraer VIC149 desde ct_phase32.txt
    m_vic = re.search(r"\b(\d{149})\b", pt_p32)
    assert m_vic, "No se encontro cadena de 149 digitos en ct_phase32"
    vic149 = m_vic.group(1)

    # Verificar contra hj_docs_WALKTHROUGH.md y bloques_salphaseion.json
    with open(os.path.join(BASE_DIR, "hj_docs_WALKTHROUGH.md"), "r", encoding="utf-8") as f:
        wt_text = f.read()
    assert vic149 in wt_text, "VIC149 no coincide con hj_docs_WALKTHROUGH.md"

    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    dbbi = bloques["dbbi"]
    faed = bloques["faed"]
    assert len(dbbi) == 91, f"len(dbbi)={len(dbbi)}"
    assert len(faed) == 570, f"len(faed)={len(faed)}"
    assert dbbi in wt_text, "dbbi no coincide con hj_docs_WALKTHROUGH.md"

    m91_expected = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
    assert len(m91_expected) == 91

    board_main = "FUBCDORA.LETHINGKYMVPS.JQZXW"
    board_var = "fubcdora/lethingkymvpszjqwx."
    dec_main, enc_main = build_vic_maps(board_main)
    dec_var, enc_var = build_vic_maps(board_var)

    dec1, tr1 = vic_decode_l2r(vic149, dec_main)
    dec2, tr2 = vic_decode_l2r(vic149, dec_var)
    assert dec1 == m91_expected and tr1 is None, f"Decode tablero principal fallo: {dec1}"
    assert dec2.upper() == m91_expected and tr2 is None, f"Decode tablero variante fallo: {dec2}"

    print(f"[OK] VIC149 ({len(vic149)} digitos): {vic149}")
    print(f"[OK] M91 ({len(m91_expected)} chars): {m91_expected}")
    print(f"[OK] dbbi ({len(dbbi)} chars): {dbbi}")
    print(f"[OK] faed ({len(faed)} chars): {faed[:40]}...{faed[-20:]}")

    return vic149, m91_expected, dbbi, faed, board_main, board_var, dec_main, enc_main, dec_var, enc_var


# ---------------------------------------------------------------------------
# 2. INVERSIONES DE M91 Y DOMINIO VIC149
# ---------------------------------------------------------------------------

def generate_m91_and_vic_candidates(vic149, m91, dec_main, enc_main, dec_var, enc_var):
    print("\n" + "=" * 72)
    print("2. CONSTRUCCION DE INVERSIONES DE M91 Y TRANSFORMACIONES EN DOMINIO VIC149")
    print("=" * 72)

    cands = {}  # label -> str (preservando etiquetas para trazabilidad)

    def add_cand(label: str, val: str, include_cases: bool = True):
        if not val:
            return
        cands[label] = val
        if include_cases and any(c.isalpha() for c in val):
            cands[f"{label}__lower"] = val.lower()
            cands[f"{label}__upper"] = val.upper()

    # 2a. M91 directo e invertido char-by-char (sin espacios y con espacios originales)
    m91_spaced = "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE"
    assert m91_spaced.replace(" ", "") == m91

    add_cand("m91_raw", m91)
    add_cand("m91_rev", m91[::-1])
    add_cand("m91_spaced", m91_spaced)
    add_cand("m91_spaced_rev", m91_spaced[::-1])

    # 2b. Inversion del orden de palabras (23 tokens y agrupando BETTER HALF -> 22 unidades)
    words_23 = m91_spaced.split(" ")
    rev_words_23_sp = " ".join(words_23[::-1])
    rev_words_23_nosp = "".join(words_23[::-1])
    add_cand("words23_rev_sp", rev_words_23_sp)
    add_cand("words23_rev_nosp", rev_words_23_nosp)

    words_22 = [
        "IN", "CASE", "YOU", "MANAGE", "TO", "CRACK", "THIS", "THE", "PRIVATE", "KEYS",
        "BELONG", "TO", "HALF", "AND", "BETTER HALF", "AND", "THEY", "ALSO", "NEED", "FUNDS", "TO", "LIVE"
    ]
    assert len(words_22) == 22
    add_cand("words22_rev_sp", " ".join(words_22[::-1]))
    add_cand("words22_rev_nosp", "".join(w.replace(" ", "") for w in words_22[::-1]))

    # Clausulas alrededor de HALF y BETTER HALF
    c1 = "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO"
    c2 = "HALF AND BETTER HALF"
    c2_swapped = "BETTER HALF AND HALF"
    c3 = "AND THEY ALSO NEED FUNDS TO LIVE"
    c3_noand = "THEY ALSO NEED FUNDS TO LIVE"

    clause_forms = [
        ("swap_half_betterhalf", f"{c1} {c2_swapped} {c3}"),
        ("swap_half_betterhalf_rev", f"{c1} {c2_swapped} {c3}"[::-1]),
        ("clauses_c3_c2_c1", f"{c3} {c2} {c1}"),
        ("clauses_c3_c2swap_c1", f"{c3} {c2_swapped} {c1}"),
        ("clauses_c3noand_c2_c1", f"{c3_noand} {c2} {c1}"),
        ("clauses_c3noand_c2swap_c1", f"{c3_noand} {c2_swapped} {c1}"),
        ("pivot_and_swap", "BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE AND IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF"),
        ("pivot_and_rev_each", f"{c1[::-1]} {c2[::-1]} {c3[::-1]}"),
        ("half_vs_betterhalf_swap_halves", "BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF"),
        ("clauses_rev_words_c1_c2_c3", " ".join(c1.split()[::-1]) + " " + " ".join(c2.split()[::-1]) + " " + " ".join(c3.split()[::-1])),
    ]
    for lbl, s in clause_forms:
        add_cand(lbl, s)
        add_cand(lbl + "_nosp", s.replace(" ", ""))

    # 2c. Subcadenas semanticas directas e invertidas
    substrings = [
        "halfandbetterhalf",
        "betterhalfandhalf",
        "half and better half",
        "better half and half",
        "theyalsoneedfundstolive",
        "they also need funds to live",
        "andtheyalsoneedfundstolive",
        "needfundstolive",
        "need funds to live",
        "fundstolive",
        "funds to live",
        "theprivatekeysbelongtohalfandbetterhalf",
        "the private keys belong to half and better half",
        "privatekeysbelongtohalfandbetterhalf",
        "belongtohalfandbetterhalf",
        "incaseyoumanagetocrackthis",
        "in case you manage to crack this",
        "managetocrackthis",
        "crackthis",
        "theprivatekeys",
        "privatekeys",
        "betterhalf",
        "half",
        "alsoneedfundstolive",
        "evilotsdnufdeen",
        "theprivatekeysbelongtohalf",
        "belongtohalf",
        "belongtobetterhalf",
    ]
    for idx, sub in enumerate(substrings):
        tag = sub.replace(" ", "_")[:24]
        add_cand(f"sub_{idx}_{tag}", sub)
        add_cand(f"subrev_{idx}_{tag}", sub[::-1])
        if " " in sub:
            add_cand(f"subwrev_{idx}_{tag}", " ".join(sub.split()[::-1]))

    # 2d. Acrosticos (primeras y ultimas letras de palabras)
    acro_23_first = "".join(w[0] for w in words_23)
    acro_23_last = "".join(w[-1] for w in words_23)
    words_22_merged = [w.replace(" ", "") for w in words_22]
    acro_22_first = "".join(w[0] for w in words_22_merged)
    acro_22_last = "".join(w[-1] for w in words_22_merged)

    for lbl, val in [
        ("acro23_first", acro_23_first),
        ("acro23_first_rev", acro_23_first[::-1]),
        ("acro23_last", acro_23_last),
        ("acro23_last_rev", acro_23_last[::-1]),
        ("acro22_first", acro_22_first),
        ("acro22_first_rev", acro_22_first[::-1]),
        ("acro22_last", acro_22_last),
        ("acro22_last_rev", acro_22_last[::-1]),
        ("acro23_first_plus_last", acro_23_first + acro_23_last),
    ]:
        add_cand(lbl, val)

    # 2e. Posiciones primas (1-based y 0-based) y zero-out en M91 y M91[::-1]
    for base_lbl, base_str in [("m91", m91), ("m91rev", m91[::-1])]:
        for idx_mode in ("1based", "0based"):
            primes_mask = [
                is_prime(i + 1) if idx_mode == "1based" else is_prime(i)
                for i in range(len(base_str))
            ]
            only_primes = "".join(ch for ch, p in zip(base_str, primes_mask) if p)
            zero_removed = "".join(ch for ch, p in zip(base_str, primes_mask) if not p)
            zero_literal = "".join("0" if p else ch for ch, p in zip(base_str, primes_mask))
            zero_space = "".join(" " if p else ch for ch, p in zip(base_str, primes_mask))
            add_cand(f"{base_lbl}_{idx_mode}_primes_only", only_primes)
            add_cand(f"{base_lbl}_{idx_mode}_primes_only_rev", only_primes[::-1])
            add_cand(f"{base_lbl}_{idx_mode}_zeroout_removed", zero_removed)
            add_cand(f"{base_lbl}_{idx_mode}_zeroout_removed_rev", zero_removed[::-1])
            add_cand(f"{base_lbl}_{idx_mode}_zeroout_0", zero_literal)
            add_cand(f"{base_lbl}_{idx_mode}_zeroout_0_rev", zero_literal[::-1])
            add_cand(f"{base_lbl}_{idx_mode}_zeroout_sp", zero_space)

    # 2f. Inversion en dominio VIC (149 digitos)
    vic149_rev = vic149[::-1]
    add_cand("vic149_raw", vic149, include_cases=False)
    add_cand("vic149_rev_digits", vic149_rev, include_cases=False)

    vic_reports = {}
    for bname, dmap, emap in [
        ("board_main_FUBCDORA.LETHINGKYMVPS.JQZXW", dec_main, enc_main),
        ("board_var_fubcdora/lethingkymvpszjqwx.", dec_var, enc_var),
    ]:
        l2r_out, l2r_tr = vic_decode_l2r(vic149_rev, dmap)
        r2l_res = vic_decode_r2l(vic149_rev, dmap)
        r2l_direct_orig = vic_decode_r2l(vic149, dmap)

        m91_rev_input = m91[::-1] if bname.startswith("board_main") else m91[::-1].lower()
        enc_rev = vic_encode(m91_rev_input, emap)
        enc_orig = vic_encode(m91 if bname.startswith("board_main") else m91.lower(), emap)

        vic_reports[bname] = {
            "vic149_rev_L2R": l2r_out,
            "vic149_rev_L2R_trailing": l2r_tr,
            "vic149_rev_R2L": r2l_res,
            "vic149_orig_R2L": r2l_direct_orig,
            "vic_encode_M91_rev": enc_rev,
            "vic_encode_M91_orig": enc_orig,
        }

        clean_l2r = re.sub(r"\[.*?\]", "", l2r_out)
        add_cand(f"{bname}_vic149rev_L2R_raw", l2r_out)
        add_cand(f"{bname}_vic149rev_L2R_clean", clean_l2r)
        add_cand(f"{bname}_vic149rev_L2R_clean_rev", clean_l2r[::-1])

        for rmode, (rstr, _) in r2l_res.items():
            rclean = re.sub(r"\[.*?\]", "", rstr)
            add_cand(f"{bname}_vic149rev_R2L_{rmode}_raw", rstr)
            add_cand(f"{bname}_vic149rev_R2L_{rmode}_clean", rclean)

        add_cand(f"{bname}_vic_encode_M91rev", enc_rev, include_cases=False)
        add_cand(f"{bname}_vic_encode_M91rev_revdigits", enc_rev[::-1], include_cases=False)

    print("Salidas literales VIC149[::-1] y VIC_encode(M91[::-1]):")
    for bname, info in vic_reports.items():
        print(f"\n--- {bname} ---")
        print(f"  VIC149[::-1] L2R (len={len(info['vic149_rev_L2R'])}, trailing={info['vic149_rev_L2R_trailing']}):")
        print(f"    {info['vic149_rev_L2R']}")
        for rmode, (rstr, rtr) in info["vic149_rev_R2L"].items():
            print(f"  VIC149[::-1] R2L [{rmode}] (len={len(rstr)}, trailing={rtr}):")
            print(f"    {rstr}")
        print(f"  VIC_encode(M91[::-1]) (len={len(info['vic_encode_M91_rev'])}):")
        print(f"    {info['vic_encode_M91_rev']}")

    return cands, vic_reports


# ---------------------------------------------------------------------------
# 3. PARTICION 45+46, ACOPLAMIENTO INVERSO, RUNNING KEY Y PERMUTACIONES NULAS
# ---------------------------------------------------------------------------

def load_english_words(min_len: int = 4, top_n: int = 30000):
    path = os.path.join(BASE_DIR, "english_ngrams_candidate.txt")
    words = set()
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for idx, line in enumerate(f):
            if idx >= top_n:
                break
            w = line.split("\t", 1)[0].strip().upper()
            if len(w) >= min_len and w.isalpha():
                words.add(w)
    by_len = {}
    for w in words:
        by_len.setdefault(len(w), set()).add(w)
    return by_len


def count_english_words(text: str, words_by_len: dict):
    """Cuenta palabras inglesas (len >= 4) en una cadena mayuscula A-Z."""
    s = text.upper()
    n = len(s)
    hits = 0
    max_wlen = 0
    found = []
    for L, wset in words_by_len.items():
        if L > n:
            continue
        for i in range(n - L + 1):
            sub = s[i : i + L]
            if sub in wset:
                hits += 1
                if L > max_wlen:
                    max_wlen = L
                if len(found) < 8:
                    found.append(sub)
    return hits, max_wlen, found


def ic_and_h2_batch(arr: np.ndarray, alpha_size: int):
    """
    Calcula IC y entropia de bigramas H2 para un lote (B, N) de enteros en [0, alpha_size)
    de forma completamente vectorizada.
    """
    B, N = arr.shape
    denom = float(N * (N - 1))
    if alpha_size <= 32:
        vals = np.arange(alpha_size, dtype=arr.dtype)[None, None, :]
        counts = (arr[:, :, None] == vals).sum(axis=1)  # (B, A)
        ic = (counts * (counts - 1)).sum(axis=1) / denom
    else:
        s_arr = np.sort(arr, axis=1)
        is_u = np.empty((B, N), dtype=bool)
        is_u[:, 0] = True
        is_u[:, 1:] = s_arr[:, 1:] != s_arr[:, :-1]
        u_starts = np.flatnonzero(is_u)
        u_lens = np.diff(np.append(u_starts, B * N)).astype(np.float64)
        ic = np.bincount(u_starts // N, weights=u_lens * (u_lens - 1.0), minlength=B) / denom

    # Bigramas: b = arr[:, :-1] * alpha_size + arr[:, 1:]
    bigrams = arr[:, :-1].astype(np.int32) * alpha_size + arr[:, 1:].astype(np.int32)
    bigrams.sort(axis=1)
    M = bigrams.shape[1]  # N - 1
    is_start = np.empty((B, M), dtype=bool)
    is_start[:, 0] = True
    is_start[:, 1:] = bigrams[:, 1:] != bigrams[:, :-1]
    starts = np.flatnonzero(is_start)
    freqs = np.diff(np.append(starts, B * M)).astype(np.float64)
    probs = freqs / float(M)
    terms = -probs * np.log2(probs)
    h2 = np.bincount(starts // M, weights=terms, minlength=B)
    return ic, h2


def apply_coupling_op(d_arr: np.ndarray, m_arr: np.ndarray, mode: str, mod_n: int) -> np.ndarray:
    if mode == "sum":
        return (d_arr + m_arr) % mod_n
    elif mode == "diff_dm":
        return (d_arr - m_arr) % mod_n
    elif mode == "beau_md":
        return (m_arr - d_arr) % mod_n
    elif mode == "xor":
        return np.bitwise_xor(d_arr, m_arr)
    raise ValueError(mode)


def ints_to_str(arr: np.ndarray, alphabet: str) -> str:
    return "".join(alphabet[int(x)] for x in arr)


def run_partition_and_coupling_analysis(m91: str, dbbi: str, faed: str, board_main: str, cands: dict):
    print("\n" + "=" * 72)
    print("3. PARTICION 45+46, ACOPLAMIENTO INVERSO Y 1.000 PERMUTACIONES NULAS")
    print("=" * 72)

    def add_c(lbl, s, include_cases=True):
        if not s:
            return
        cands[lbl] = s
        if include_cases and any(ch.isalpha() for ch in s):
            cands[f"{lbl}__lower"] = s.lower()
            cands[f"{lbl}__upper"] = s.upper()

    # 3a. Particion 45+46 y 46+45 de M91, M91[::-1], dbbi, dbbi[::-1]
    V28 = board_main  # FUBCDORA.LETHINGKYMVPS.JQZXW
    v28_idx = {ch: i for i, ch in enumerate(V28)}

    targets_91 = {
        "M91": m91,
        "M91rev": m91[::-1],
        "dbbi": dbbi.upper(),
        "dbbirev": dbbi[::-1].upper(),
    }
    for name, s in targets_91.items():
        for cut in (45, 46):
            h1, h2 = s[:cut], s[cut:]
            add_c(f"part_{name}_{cut}_swap", h2 + h1)
            add_c(f"part_{name}_{cut}_rev1", h1[::-1] + h2)
            add_c(f"part_{name}_{cut}_rev2", h1 + h2[::-1])
            add_c(f"part_{name}_{cut}_revboth", h1[::-1] + h2[::-1])
            add_c(f"part_{name}_{cut}_swaprevboth", h2[::-1] + h1[::-1])
            # Entrelazado
            inter1 = "".join(a + b for a, b in zip(h1, h2)) + (h1[len(h2):] if len(h1) > len(h2) else h2[len(h1):])
            inter2 = "".join(b + a for a, b in zip(h1, h2)) + (h1[len(h2):] if len(h1) > len(h2) else h2[len(h1):])
            add_c(f"part_{name}_{cut}_inter1", inter1)
            add_c(f"part_{name}_{cut}_inter2", inter2)
            # Mitad contra mitad (longitud min(len(h1), len(h2)) = 45)
            L = min(len(h1), len(h2))
            x_a = np.array([ord(c) - ord("A") for c in h1[:L]], dtype=np.int32)
            x_b = np.array([ord(c) - ord("A") for c in h2[:L]], dtype=np.int32)
            for op in ("sum", "diff_dm", "beau_md"):
                res26 = apply_coupling_op(x_a, x_b, op, 26)
                add_c(f"part_{name}_{cut}_halfop26_{op}", "".join(chr(65 + int(v)) for v in res26))
            vx_a = np.array([v28_idx[c] for c in h1[:L]], dtype=np.int32)
            vx_b = np.array([v28_idx[c] for c in h2[:L]], dtype=np.int32)
            for op in ("sum", "diff_dm", "beau_md"):
                res28 = apply_coupling_op(vx_a, vx_b, op, 28)
                add_c(f"part_{name}_{cut}_halfopV28_{op}", "".join(V28[int(v)] for v in res28))
            if "dbbi" in name:
                d_a = np.array([ord(c) - ord("A") for c in h1[:L]], dtype=np.int32)
                d_b = np.array([ord(c) - ord("A") for c in h2[:L]], dtype=np.int32)
                for op in ("sum", "diff_dm", "beau_md"):
                    res9 = apply_coupling_op(d_a, d_b, op, 9)
                    add_c(f"part_{name}_{cut}_halfop9_{op}", "".join(chr(97 + int(v)) for v in res9))
            # XOR ASCII mitad contra mitad
            xor_ab = bytes(ord(a) ^ ord(b) for a, b in zip(h1[:L], h2[:L]))
            add_c(f"part_{name}_{cut}_halfxor_hex", xor_ab.hex(), include_cases=False)

    # 3b. Acoplamiento inverso dbbi <-> M91[::-1] y dbbi[::-1] <-> M91 (shifts 0..90)
    words_by_len = load_english_words(min_len=4, top_n=30000)
    ALPHA26 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    ALPHA9 = "abcdefghi"

    # Precalcular 1000 permutaciones nulas de dbbi (preservando histograma)
    rng = np.random.default_rng(20261126)
    dbbi_idx26 = np.array([ord(c) - ord("a") for c in dbbi], dtype=np.int32)
    dbbi_dig1 = dbbi_idx26 + 1
    dbbi_v28 = np.array([v28_idx[c.upper()] for c in dbbi], dtype=np.int32)
    dbbi_asc_low = np.array([ord(c) for c in dbbi], dtype=np.int32)
    dbbi_asc_dig = np.array([ord(str(ord(c) - ord("a") + 1)) for c in dbbi], dtype=np.int32)

    N_PERM = 1000
    perm_idx = np.array([rng.permutation(91) for _ in range(N_PERM)], dtype=np.int32)
    null_dbbi_idx26 = dbbi_idx26[perm_idx]
    null_dbbi_dig1 = dbbi_dig1[perm_idx]
    null_dbbi_v28 = dbbi_v28[perm_idx]
    null_dbbi_asc_low = dbbi_asc_low[perm_idx]
    null_dbbi_asc_dig = dbbi_asc_dig[perm_idx]

    m91_rev = m91[::-1]
    m91_idx26 = np.array([ord(c) - ord("A") for c in m91], dtype=np.int32)
    m91rev_idx26 = np.array([ord(c) - ord("A") for c in m91_rev], dtype=np.int32)
    m91_v28 = np.array([v28_idx[c] for c in m91], dtype=np.int32)
    m91rev_v28 = np.array([v28_idx[c] for c in m91_rev], dtype=np.int32)
    m91_asc_up = np.array([ord(c) for c in m91], dtype=np.int32)
    m91rev_asc_up = np.array([ord(c) for c in m91_rev], dtype=np.int32)

    pairs = [
        ("dbbi_vs_M91rev", dbbi_idx26, dbbi_dig1, dbbi_v28, dbbi_asc_low, dbbi_asc_dig, m91rev_idx26, m91rev_v28, m91rev_asc_up),
        ("dbbirev_vs_M91", dbbi_idx26[::-1], dbbi_dig1[::-1], dbbi_v28[::-1], dbbi_asc_low[::-1], dbbi_asc_dig[::-1], m91_idx26, m91_v28, m91_asc_up),
    ]

    # Definir configuraciones de acoplamiento
    configs = [
        ("mod26_sum", "idx26", "sum", 26, ALPHA26, True),
        ("mod26_diff_dm", "idx26", "diff_dm", 26, ALPHA26, True),
        ("mod26_beau_md", "idx26", "beau_md", 26, ALPHA26, True),
        ("vic28_sum", "v28", "sum", 28, V28, True),
        ("vic28_diff_dm", "v28", "diff_dm", 28, V28, True),
        ("vic28_beau_md", "v28", "beau_md", 28, V28, True),
        ("vic28_dig_sum", "dig_v28", "sum", 28, V28, True),
        ("vic28_dig_diff", "dig_v28", "diff_dm", 28, V28, True),
        ("vic28_dig_beau", "dig_v28", "beau_md", 28, V28, True),
        ("mod9_sum", "mod9", "sum", 9, ALPHA9, False),
        ("mod9_diff_dm", "mod9", "diff_dm", 9, ALPHA9, False),
        ("mod9_beau_md", "mod9", "beau_md", 9, ALPHA9, False),
        ("xor_ascii_low_up", "asc_lu", "xor", 256, None, False),
        ("xor_ascii_dig_up", "asc_du", "xor", 256, None, True),
    ]

    # Para velocidad y exactitud:
    # - En los 91 shifts reales evaluamos IC, H2 y palabras inglesas para TODOS los shifts 0..90.
    # - En las 1000 permutaciones nulas evaluamos shift 0 (distribucion por shift: N=1000)
    #   Y ademas maximo/minimo sobre los 91 shifts en las 1000 permutaciones para IC/H2
    #   (control estricto de comparaciones multiples).
    max_z_global = -999.0
    stat_rows = []
    t0 = time.time()

    for pair_name, d26, ddig1, dv28, dasc_lu, dasc_du, m26, mv28, masc_up in pairs:
        # Matriz de shifts (91, 91) para M
        shifts = np.arange(91)
        idx_mat = (np.arange(91)[None, :] + shifts[:, None]) % 91
        m26_rot = m26[idx_mat]
        mv28_rot = mv28[idx_mat]
        masc_rot = masc_up[idx_mat]

        for cfg_name, dom, op, mod_n, alpha_str, check_words in configs:
            if dom == "idx26":
                d_obs = d26
                d_null = null_dbbi_idx26
                m_rot = m26_rot
            elif dom == "v28":
                d_obs = dv28
                d_null = null_dbbi_v28
                m_rot = mv28_rot
            elif dom == "dig_v28":
                d_obs = ddig1
                d_null = null_dbbi_dig1
                m_rot = mv28_rot
            elif dom == "mod9":
                d_obs = d26 % 9
                d_null = null_dbbi_idx26 % 9
                m_rot = m26_rot % 9
            elif dom == "asc_lu":
                d_obs = dasc_lu
                d_null = null_dbbi_asc_low
                m_rot = masc_rot
            elif dom == "asc_du":
                d_obs = dasc_du
                d_null = null_dbbi_asc_dig
                m_rot = masc_rot
            else:
                continue

            # Observado sobre todos los 91 shifts
            obs_mat = apply_coupling_op(d_obs[None, :], m_rot, op, mod_n)
            obs_ic, obs_h2 = ic_and_h2_batch(obs_mat, mod_n)

            # Guardar candidatos de shift 0 y los mejores IC/H2/palabras
            best_ic_s = int(np.argmax(obs_ic))
            best_h2_s = int(np.argmin(obs_h2))

            # Nulo: shift 0 sobre 1000 permutaciones + extremos sobre 91 shifts
            null_s0 = apply_coupling_op(d_null, m_rot[0][None, :], op, mod_n)
            null_ic_0, null_h2_0 = ic_and_h2_batch(null_s0, mod_n)

            # Max IC y min H2 sobre los 91 shifts para las 1000 permutaciones
            null_max_ic = np.zeros(N_PERM, dtype=np.float64)
            null_min_h2 = np.full(N_PERM, 999.0, dtype=np.float64)
            for s in range(91):
                ns = apply_coupling_op(d_null, m_rot[s][None, :], op, mod_n)
                ic_s, h2_s = ic_and_h2_batch(ns, mod_n)
                null_max_ic = np.maximum(null_max_ic, ic_s)
                null_min_h2 = np.minimum(null_min_h2, h2_s)

            # Palabras inglesas si aplica
            obs_max_w = 0
            obs_max_w_s = 0
            obs_best_words = []
            null_w_mean = 0.0
            null_w_std = 0.0
            z_w = 0.0
            if check_words and alpha_str is not None:
                for s in range(91):
                    txt_s = ints_to_str(obs_mat[s], alpha_str)
                    wh, _, wf = count_english_words(txt_s, words_by_len)
                    if wh > obs_max_w:
                        obs_max_w = wh
                        obs_max_w_s = s
                        obs_best_words = wf
                null_w_arr = np.empty(N_PERM, dtype=np.float64)
                for p_i in range(N_PERM):
                    txt_n = ints_to_str(null_s0[p_i], alpha_str)
                    wh_n, _, _ = count_english_words(txt_n, words_by_len)
                    null_w_arr[p_i] = wh_n
                null_w_mean = float(np.mean(null_w_arr))
                null_w_std = float(np.std(null_w_arr)) or 1e-9
                z_w = (obs_max_w - null_w_mean) / null_w_std

            # Z-scores contra nulo de 1000 permutaciones
            ic_obs_max = float(np.max(obs_ic))
            h2_obs_min = float(np.min(obs_h2))

            z_ic_single = (ic_obs_max - float(np.mean(null_ic_0))) / (float(np.std(null_ic_0)) or 1e-9)
            z_ic_family = (ic_obs_max - float(np.mean(null_max_ic))) / (float(np.std(null_max_ic)) or 1e-9)

            z_h2_single = (float(np.mean(null_h2_0)) - h2_obs_min) / (float(np.std(null_h2_0)) or 1e-9)
            z_h2_family = (float(np.mean(null_min_h2)) - h2_obs_min) / (float(np.std(null_min_h2)) or 1e-9)

            max_z_global = max(max_z_global, z_ic_family, z_h2_family)

            # Guardar candidatos de acoplamiento al pool
            for tag_s, sh in [("s0", 0), (f"bestIC_s{best_ic_s}", best_ic_s), (f"bestH2_s{best_h2_s}", best_h2_s), (f"bestW_s{obs_max_w_s}", obs_max_w_s)]:
                row_vals = obs_mat[sh]
                if alpha_str is not None:
                    s_out = ints_to_str(row_vals, alpha_str)
                    add_c(f"coup_{pair_name}_{cfg_name}_{tag_s}", s_out)
                else:
                    b_out = bytes(int(v) for v in row_vals)
                    add_c(f"coup_{pair_name}_{cfg_name}_{tag_s}_hex", b_out.hex(), include_cases=False)
                    if all(32 <= v <= 126 for v in b_out):
                        add_c(f"coup_{pair_name}_{cfg_name}_{tag_s}_asc", b_out.decode("ascii"))
            # Tambien todos los 91 shifts para mod26 / vic28 / mod9 (son solo 91 strings por op)
            for s in range(91):
                if alpha_str is not None:
                    add_c(f"coup_{pair_name}_{cfg_name}_s{s}", ints_to_str(obs_mat[s], alpha_str), include_cases=False)

            stat_rows.append({
                "pair": pair_name,
                "cfg": cfg_name,
                "obs_max_ic": ic_obs_max,
                "best_ic_shift": best_ic_s,
                "null_ic_s0_mean": float(np.mean(null_ic_0)),
                "null_ic_s0_std": float(np.std(null_ic_0)),
                "null_max_ic_mean": float(np.mean(null_max_ic)),
                "null_max_ic_std": float(np.std(null_max_ic)),
                "z_ic_single": z_ic_single,
                "z_ic_family": z_ic_family,
                "obs_min_h2": h2_obs_min,
                "best_h2_shift": best_h2_s,
                "null_h2_s0_mean": float(np.mean(null_h2_0)),
                "null_min_h2_mean": float(np.mean(null_min_h2)),
                "null_min_h2_std": float(np.std(null_min_h2)),
                "z_h2_single": z_h2_single,
                "z_h2_family": z_h2_family,
                "obs_max_words": obs_max_w,
                "best_w_shift": obs_max_w_s,
                "best_words": obs_best_words,
                "z_words_single": z_w,
            })

    elapsed = time.time() - t0
    print(f"Benchmark 1.000 permutaciones x 91 shifts completado en {elapsed:.2f}s.")
    print(f"Maximo Z-score family-wise (IC / H2) observado: {max_z_global:.3f} sigma (umbral > 3.5 sigma)")
    print("\nResumen estadistico (ordenado por z_ic_family desc):")
    for r in sorted(stat_rows, key=lambda x: max(x["z_ic_family"], x["z_h2_family"]), reverse=True)[:14]:
        w_info = f"words={r['obs_max_words']}(z_s0={r['z_words_single']:.2f},{r['best_words'][:3]})" if r["obs_max_words"] > 0 else "words=0"
        print(
            f"  {r['pair']} | {r['cfg']:18s} | "
            f"IC={r['obs_max_ic']:.4f} (s={r['best_ic_shift']:2d}, nullMax={r['null_max_ic_mean']:.4f}+-{r['null_max_ic_std']:.4f}, z_fam={r['z_ic_family']:+.2f}, z_s0={r['z_ic_single']:+.2f}) | "
            f"H2={r['obs_min_h2']:.4f} (s={r['best_h2_shift']:2d}, z_fam={r['z_h2_family']:+.2f}) | {w_info}"
        )

    # 3c. Running key (Vigenere, Beaufort, Autokey) con M91 y M91[::-1] sobre dbbi y faed
    print("\n--- Running Key y Autokey (M91 y M91[::-1] sobre dbbi y faed) ---")
    rk_stats = []
    for target_name, target_str in [("dbbi", dbbi), ("faed", faed)]:
        t26 = np.array([ord(c) - ord("a") for c in target_str], dtype=np.int32)
        tv28 = np.array([v28_idx[c.upper()] for c in target_str], dtype=np.int32)
        N = len(target_str)

        for key_name, key_str in [
            ("M91", m91),
            ("M91rev", m91[::-1]),
            ("M91_h45", m91[:45]),
            ("M91_h46", m91[45:]),
            ("M91rev_h45", m91[::-1][:45]),
            ("M91rev_h46", m91[::-1][45:]),
        ]:
            k26_primer = [ord(c) - ord("A") for c in key_str]
            kv28_primer = [v28_idx[c] for c in key_str]

            for mod_lbl, t_arr, k_primer, mod_n, alpha_str in [
                ("mod26", t26, k26_primer, 26, ALPHA26),
                ("vic28", tv28, kv28_primer, 28, V28),
                ("mod9", t26 % 9, [x % 9 for x in k26_primer], 9, ALPHA9),
            ]:
                # Repetido ciclicamente (Vigenere/Beaufort)
                k_rep = np.array([k_primer[i % len(k_primer)] for i in range(N)], dtype=np.int32)
                for op in ("sum", "diff_dm", "beau_md"):
                    out_arr = apply_coupling_op(t_arr, k_rep, op, mod_n)
                    s_out = ints_to_str(out_arr, alpha_str)
                    ic_v, h2_v = ic_and_h2_batch(out_arr[None, :], mod_n)
                    wh, mw, wf = count_english_words(s_out, words_by_len) if mod_n >= 26 else (0, 0, [])
                    add_c(f"rk_{target_name}_{key_name}_{mod_lbl}_{op}", s_out, include_cases=False)
                    rk_stats.append((target_name, key_name, mod_lbl, f"rep_{op}", float(ic_v[0]), float(h2_v[0]), wh, wf))

                # Plaintext Autokey (Vigenere dec: p[i]=(c[i]-k[i])%M, Beaufort: p[i]=(k[i]-c[i])%M)
                for ak_mode in ("vig_dec", "beau_dec", "ct_autokey_vig", "ct_autokey_beau"):
                    p_out = np.empty(N, dtype=np.int32)
                    key_stream = list(k_primer)
                    for i in range(N):
                        k_i = key_stream[i]
                        c_i = int(t_arr[i])
                        if ak_mode in ("vig_dec", "ct_autokey_vig"):
                            p_i = (c_i - k_i) % mod_n
                        else:
                            p_i = (k_i - c_i) % mod_n
                        p_out[i] = p_i
                        if len(key_stream) < N:
                            key_stream.append(p_i if "ct_autokey" not in ak_mode else c_i)
                    s_out = ints_to_str(p_out, alpha_str)
                    ic_v, h2_v = ic_and_h2_batch(p_out[None, :], mod_n)
                    wh, mw, wf = count_english_words(s_out, words_by_len) if mod_n >= 26 else (0, 0, [])
                    add_c(f"ak_{target_name}_{key_name}_{mod_lbl}_{ak_mode}", s_out, include_cases=False)
                    rk_stats.append((target_name, key_name, mod_lbl, ak_mode, float(ic_v[0]), float(h2_v[0]), wh, wf))

    for row in sorted(rk_stats, key=lambda r: (r[6], r[4]), reverse=True)[:10]:
        print(f"  {row[0]} | {row[1]:10s} | {row[2]:5s} | {row[3]:15s} | IC={row[4]:.4f} H2={row[5]:.4f} words={row[6]} {row[7][:3]}")

    return stat_rows, max_z_global, rk_stats


# ---------------------------------------------------------------------------
# 4. EVALUACION MASIVA CONTRA EL ORACULO (3 CANDADOS + SECP256K1)
# ---------------------------------------------------------------------------

def evaluate_all_in_oracle(cands: dict):
    print("\n" + "=" * 72)
    print("4. EVALUACION EN ORACULO (salphaseion, p32_trailing, cosmic, secp256k1)")
    print("=" * 72)

    # Cargar SOLO los 3 candados permitidos (NO ct_urlblob.txt)
    targets = {
        "ct_salphaseion.txt": load_b64_ct("ct_salphaseion.txt"),
        "ct_p32_trailing.txt": load_b64_ct("ct_p32_trailing.txt"),
        "ct_cosmic.txt": load_b64_ct("ct_cosmic.txt"),
    }

    tokens = [
        "thispassword",
        "enter",
        "shabef",
        "anstoo",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "yellowblueprimes",
    ]

    # Construir conjunto deduplicado de cadenas candidatas y passphrases a evaluar
    base_strings = []
    seen_str = set()
    for lbl, s in cands.items():
        if s not in seen_str:
            seen_str.add(s)
            base_strings.append((lbl, s))

    # Combinaciones con los 7 tokens sobre candidatos base
    # Para mantener escala manejable y completa, aplicamos combinaciones con tokens
    # a los candidatos principales (todos los no-shift-exhaustivos, mas los mejores shifts).
    core_strings = [(lbl, s) for lbl, s in base_strings if not ("coup_" in lbl and "_s" in lbl and not any(tag in lbl for tag in ("_s0", "bestIC", "bestH2", "bestW")))]

    passphrases = []  # (origin_label, bytes_passphrase)
    seen_pp = set()

    def add_pp(lbl: str, pp: bytes):
        if pp not in seen_pp:
            seen_pp.add(pp)
            passphrases.append((lbl, pp))

    secp_blobs = []  # (origin_label, bytes_32_plus)
    seen_secp = set()

    def add_secp(lbl: str, b: bytes):
        if len(b) >= 32 and b not in seen_secp:
            seen_secp.add(b)
            secp_blobs.append((lbl, b))

    for lbl, s in base_strings:
        sb = s.encode("utf-8")
        h_bytes = hashlib.sha256(sb).digest()
        h_hex = h_bytes.hex()
        add_pp(f"{lbl}|raw", sb)
        add_pp(f"{lbl}|sha256hex", h_hex.encode("ascii"))
        add_secp(f"{lbl}|sha256raw", h_bytes)
        if len(sb) >= 32:
            add_secp(f"{lbl}|rawbytes", sb)
        if len(s) == 64 and all(c in "0123456789abcdefABCDEF" for c in s):
            add_secp(f"{lbl}|hex2bytes", bytes.fromhex(s))

    for lbl, s in core_strings:
        for tok in tokens:
            for sep in ("", ":", "_", " "):
                c1 = f"{s}{sep}{tok}"
                c2 = f"{tok}{sep}{s}"
                for ctag, comb in ((f"{lbl}+{tok}({sep})", c1), (f"{tok}+{lbl}({sep})", c2)):
                    cb = comb.encode("utf-8")
                    hb = hashlib.sha256(cb).digest()
                    hhex = hb.hex()
                    add_pp(f"{ctag}|raw", cb)
                    add_pp(f"{ctag}|sha256hex", hhex.encode("ascii"))
                    add_secp(f"{ctag}|sha256raw", hb)

    # Combinaciones extra: sha256hex(c) + token y token + sha256hex(c) sobre nucleo de M91/VIC/dbbi
    top_core = [
        (lbl, s) for lbl, s in core_strings
        if not lbl.startswith("part_") and not lbl.startswith("rk_") and not lbl.startswith("ak_")
    ]
    for lbl, s in top_core:
        sh = hashlib.sha256(s.encode("utf-8")).hexdigest()
        for tok in tokens:
            for ctag, comb in ((f"sha({lbl})+{tok}", sh + tok), (f"{tok}+sha({lbl})", tok + sh)):
                cb = comb.encode("utf-8")
                add_pp(f"{ctag}|raw", cb)
                add_pp(f"{ctag}|sha256hex", hashlib.sha256(cb).hexdigest().encode("ascii"))

    print(f"Cadenas base unicas: {len(base_strings)} (nucleo para combos: {len(core_strings)})", flush=True)
    print(f"Passphrases unicas a evaluar en AES: {len(passphrases)}", flush=True)
    print(f"Bloques unicos >=32B a evaluar en secp256k1: {len(secp_blobs)}", flush=True)

    t0 = time.time()
    aes_evals = 0
    aes_hits = []
    for tname, ct_raw in targets.items():
        t_cand0 = time.time()
        salt = ct_raw[8:16]
        ct_enc = ct_raw[16:]
        for lbl, pp in passphrases:
            key, iv = gsmg_oracle.openssl_kdf(pp, salt, md="sha256")
            pt = gsmg_oracle.decrypt_aes_cbc_key_iv(ct_enc, key, iv)
            res = gsmg_oracle.evaluate_plaintext(pt)
            aes_evals += 1
            if res is not None:
                aes_hits.append((tname, lbl, res))
                print(f"[HIT AES] target={tname} label={lbl} tipo={res['tipo']}", flush=True)
        print(f"  -> Target {tname} completado en {time.time() - t_cand0:.2f}s", flush=True)

    t_secp0 = time.time()
    secp_evals = 0
    secp_hits = []
    for lbl, blob in secp_blobs:
        res_s = gsmg_oracle.check_secp256k1_matches(blob)
        secp_evals += 1
        if res_s is not None:
            secp_hits.append((lbl, res_s))
            print(f"[HIT SECP256K1] label={lbl} res={res_s}", flush=True)
    print(f"  -> secp256k1 ({secp_evals} evals) completado en {time.time() - t_secp0:.2f}s", flush=True)

    dt = time.time() - t0
    print(f"\nEvaluacion completada en {dt:.2f}s:")
    print(f"  Evaluaciones AES totales : {aes_evals} ({len(passphrases)} passphrases x {len(targets)} candados)")
    print(f"  Evaluaciones secp256k1   : {secp_evals}")
    print(f"  Total evaluaciones oraculo: {aes_evals + secp_evals}")
    print(f"  Hits AES                 : {len(aes_hits)}")
    print(f"  Hits secp256k1           : {len(secp_hits)}")

    return {
        "unique_base_strings": len(base_strings),
        "unique_passphrases": len(passphrases),
        "aes_evals": aes_evals,
        "secp_evals": secp_evals,
        "total_evals": aes_evals + secp_evals,
        "aes_hits": aes_hits,
        "secp_hits": secp_hits,
    }


def main():
    vic149, m91, dbbi, faed, b_main, b_var, dec_m, enc_m, dec_v, enc_v = run_positive_controls()
    cands, vic_reports = generate_m91_and_vic_candidates(vic149, m91, dec_m, enc_m, dec_v, enc_v)
    stat_rows, max_z, rk_stats = run_partition_and_coupling_analysis(m91, dbbi, faed, b_main, cands)
    eval_summary = evaluate_all_in_oracle(cands)

    print("\n" + "=" * 72)
    print("RESUMEN FINAL")
    print("=" * 72)
    print(f"Max Z-score frente a 1.000 permutaciones nulas (family-wise): {max_z:.4f} sigma")
    print(f"Total evaluaciones oraculo: {eval_summary['total_evals']} (AES={eval_summary['aes_evals']}, secp256k1={eval_summary['secp_evals']})")
    print(f"Total hits: AES={len(eval_summary['aes_hits'])}, secp256k1={len(eval_summary['secp_hits'])}")


if __name__ == "__main__":
    main()
