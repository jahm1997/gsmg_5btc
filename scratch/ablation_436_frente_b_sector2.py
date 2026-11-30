# -*- coding: utf-8 -*-
"""
Auditoria integral:
1. Ablacion estadistica (N=2000 permutaciones) del modelo de 436 tokens en faed.
2. Frente B: faed (436 tokens, 538 chars iniciales, 570 chars) como flujo de datos/mascara,
   incluyendo Base-25 BigInt, pares (fila, col) 5x5, cruces byte a byte contra p32_trail (436 B)
   y monologo del Arquitecto (1539 B), y solver LSB-a-MSB en Base-10 (EBCDIC cp1141/cp273 y Base64).
3. Sector 2 aislado (145 tokens = 5x29) vs prosa de 145 B ("Raising the stakes..."),
   transposiciones 5x29 / 29x5, acoplamiento con cfob (29c) y hint29 (29c).
4. Evaluacion de candidatos (crudos y hex(sha256)) en gsmg_oracle.py (3 candados + secp256k1)
   con controles positivos activos.
"""

import base64
import hashlib
import json
import math
import os
import random
import sys
import time
from collections import Counter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import gsmg_oracle

SEED = 20261125
N_PERM = 2000

HIST_ESPERADO = {
    "a": 54, "b": 49, "c": 52, "d": 49, "e": 69,
    "f": 57, "g": 107, "h": 58, "i": 75,
}


def tokenizar_vic(s: str, escapes=("g", "i")):
    toks = []
    idx = 0
    n = len(s)
    sobrantes = 0
    while idx < n:
        ch = s[idx]
        if ch in escapes:
            if idx + 1 < n:
                toks.append(ch + s[idx + 1])
                idx += 2
            else:
                sobrantes += 1
                idx += 1
        else:
            toks.append(ch)
            idx += 1
    return toks, sobrantes


def calc_ic(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def calc_entropias_tokens(toks):
    n = len(toks)
    c1 = Counter(toks)
    h1 = -sum((v / n) * math.log2(v / n) for v in c1.values())
    bigrams = list(zip(toks[:-1], toks[1:]))
    nb = len(bigrams)
    c2 = Counter(bigrams)
    h2 = -sum((v / nb) * math.log2(v / nb) for v in c2.values())
    # Entropia condicional aproximada H(X_t | X_{t-1}) = H2 - H1
    h_cond = h2 - h1
    return h1, h2, h_cond, len(c1), len(c2)


def int_to_bytes_be(val: int) -> bytes:
    if val <= 0:
        return b"\x00"
    length = (val.bit_length() + 7) // 8
    return val.to_bytes(length, "big")


def digits_to_bytes_base(digits, base: int) -> bytes:
    val = 0
    for d in digits:
        val = val * base + d
    return int_to_bytes_be(val)


def load_quadgrams():
    qpath = os.path.join(BASE_DIR, "quadgrams_generated.tsv")
    qg = {}
    if os.path.exists(qpath):
        with open(qpath, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) == 2:
                    qg[parts[0].upper()] = float(parts[1])
    floor = (min(qg.values()) - 1.5) if qg else -12.0
    return qg, floor


def score_quadgrams(text: str, qg: dict, floor: float) -> float:
    u = "".join(ch for ch in text.upper() if "A" <= ch <= "Z")
    if len(u) < 4:
        return floor
    return sum(qg.get(u[i:i + 4], floor) for i in range(len(u) - 3)) / (len(u) - 3)


def check_text_metrics(data: bytes, label: str, qg: dict, floor: float):
    r_asc = gsmg_oracle.racha_imprimible(data)
    pr_asc = sum(1 for b in data if 32 <= b <= 126 or b in (9, 10, 13)) / max(1, len(data))
    ent = gsmg_oracle.entropia_shannon(data)
    best_qg = -99.0
    if pr_asc >= 0.70 and len(data) >= 12:
        txt = "".join(chr(b) for b in data if 65 <= b <= 90 or 97 <= b <= 122)
        if len(txt) >= 8:
            best_qg = score_quadgrams(txt, qg, floor)
    # Revisar cp273 (base de cp1141)
    r_eb = 0
    pr_eb = 0.0
    try:
        dec_eb = data.decode("cp273", errors="strict")
        b_eb = dec_eb.encode("latin1", errors="ignore")
        r_eb = gsmg_oracle.racha_imprimible(b_eb)
        pr_eb = sum(1 for b in b_eb if 32 <= b <= 126 or b in (9, 10, 13)) / max(1, len(b_eb))
    except Exception:
        pass
    return {
        "label": label,
        "len": len(data),
        "racha_asc": r_asc,
        "ratio_asc": pr_asc,
        "racha_eb": r_eb,
        "ratio_eb": pr_eb,
        "ent": ent,
        "qg": best_qg,
    }


def make_ebcdic_cp1141_allowed_sets():
    # cp1141 es cp273 con 0x9F = Euro (U+20AC) en lugar de U+00A4
    printable_ascii = [chr(c) for c in range(32, 127)] + ["\r", "\n", "\t"]
    eb_full = set()
    for ch in printable_ascii:
        eb_full.add(ch.encode("cp273")[0])
    # Permitir tambien caracteres alfanumericos + espacio + signos basicos
    basic_chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,;:!?-_+/=()[]'\"\r\n"
    eb_strict = {ch.encode("cp273")[0] for ch in basic_chars}
    return eb_full, eb_strict


def solve_base10_lsb_to_msb(s: str, allowed_bytes: set, allow_pad_eq_at_lsb: bool = False, max_solutions: int = 20):
    """
    Backtracking LSB-a-MSB sobre s (alfabeto <= 10 simbolos) -> mapeo inyectivo a {0..9}
    tal que cada byte de int(digits, 10) en big-endian pertenezca a allowed_bytes.
    """
    letters_in_s = []
    seen = set()
    for ch in reversed(s):
        if ch not in seen:
            seen.add(ch)
            letters_in_s.append(ch)
    n_let = len(letters_in_s)
    if n_let > 10:
        return [], 0

    n_str = len(s)
    max_guaranteed_bytes = min(n_str // 8, 16)

    # Orden de asignacion por bloques de 8 chars desde LSB
    assign_order = []
    assigned_set = set()
    for k in range(1, max_guaranteed_bytes + 1):
        for ch in reversed(s[-8 * k:]):
            if ch not in assigned_set:
                assigned_set.add(ch)
                assign_order.append(ch)
    for ch in letters_in_s:
        if ch not in assigned_set:
            assigned_set.add(ch)
            assign_order.append(ch)

    char_to_idx = {ch: i for i, ch in enumerate(assign_order)}

    # Precalcular coeficientes lineales: D mod 256^k = sum(coeff[k][i] * d_i) mod 256^k
    req_masks = [0] * (max_guaranteed_bytes + 1)
    coeffs = [[0] * n_let for _ in range(max_guaranteed_bytes + 1)]
    for k in range(1, max_guaranteed_bytes + 1):
        mod_k = 1 << (8 * k)
        mask_req = 0
        p10 = 1
        for pos in range(8 * k):
            idx_c = char_to_idx[s[n_str - 1 - pos]]
            mask_req |= (1 << idx_c)
            coeffs[k][idx_c] = (coeffs[k][idx_c] + p10) % mod_k
            p10 = (p10 * 10) % mod_k
        req_masks[k] = mask_req

    step_checks = [[] for _ in range(n_let + 1)]
    covered_mask = 0
    k_done = 0
    for idx_step in range(1, n_let + 1):
        covered_mask |= (1 << (idx_step - 1))
        while k_done < max_guaranteed_bytes and (req_masks[k_done + 1] & covered_mask) == req_masks[k_done + 1]:
            k_done += 1
            step_checks[idx_step].append(k_done)

    # Convertir s completo a indices para verificacion final rapida
    s_indices = [char_to_idx[ch] for ch in s]
    d_assign = [0] * n_let
    used_digits = [False] * 10
    solutions = []
    nodes_visited = 0

    def check_bytes_up_to(k_bytes: int) -> bool:
        mod_mask = (1 << (8 * k_bytes)) - 1
        c_row = coeffs[k_bytes]
        val = 0
        for i in range(n_let):
            val += c_row[i] * d_assign[i]
        mod_val = val & mod_mask
        for byte_idx in range(k_bytes):
            b = (mod_val >> (8 * byte_idx)) & 0xFF
            if allow_pad_eq_at_lsb and byte_idx <= 1 and b == 61:
                continue
            if b not in allowed_bytes:
                return False
        return True

    def backtrack(step: int):
        nonlocal nodes_visited
        if len(solutions) >= max_solutions:
            return
        if step == n_let:
            nodes_visited += 1
            val = 0
            for idx_c in s_indices:
                val = val * 10 + d_assign[idx_c]
            raw_b = int_to_bytes_be(val)
            for idx_b, b in enumerate(raw_b):
                if allow_pad_eq_at_lsb and idx_b >= len(raw_b) - 2 and b == 61:
                    continue
                if b not in allowed_bytes:
                    return
            mp = {assign_order[i]: d_assign[i] for i in range(n_let)}
            solutions.append((mp, raw_b))
            return

        checks_here = step_checks[step + 1]
        max_k = checks_here[-1] if checks_here else 0
        for d in range(10):
            if used_digits[d]:
                continue
            d_assign[step] = d
            used_digits[d] = True
            nodes_visited += 1
            if max_k == 0 or check_bytes_up_to(max_k):
                backtrack(step + 1)
            used_digits[d] = False
            if len(solutions) >= max_solutions:
                return

    backtrack(0)
    return solutions, nodes_visited


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    t0 = time.time()
    rng = random.Random(SEED)

    # Cargar insumos reales
    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    faed = bloques["faed"]
    dbbi = bloques["dbbi"]
    assert len(faed) == 570
    assert dict(Counter(faed)) == HIST_ESPERADO

    with open(os.path.join(BASE_DIR, "architect_full_monologue.txt"), "r", encoding="utf-8") as f:
        monologo_txt = f.read().strip()
    assert len(monologo_txt) == 1539

    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
        ct_p32_full = base64.b64decode(b"".join(f.read().split()))

    candados = gsmg_oracle.cargar_4_candados(BASE_DIR)
    candados_3 = [
        ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
        ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
        ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
    ]

    # =========================================================================
    # 0. CONTROLES POSITIVOS OBLIGATORIOS
    # =========================================================================
    print("=== 0. CONTROLES POSITIVOS ===")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p2 and res_p2["tipo"] == "ASCII_TEXT" and res_p2["racha"] == 648

    pw_p32 = hashlib.sha256(
        b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    ).hexdigest().encode("ascii")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32_full, pw_p32, md="sha256")
    assert res_p32 and res_p32["tipo"] == "ASCII_TEXT" and res_p32["racha"] == 447
    pt_p32_full = res_p32["pt"]
    assert len(pt_p32_full) == 2422

    zona_b_raw = pt_p32_full[447:1986]
    p32_trail = pt_p32_full[1986:2422]
    prosa_145 = pt_p32_full[2143:2288]
    assert len(zona_b_raw) == 1539
    assert len(p32_trail) == 436
    assert len(prosa_145) == 145
    assert prosa_145.startswith(b"Raising the stakes") and prosa_145.endswith(b"first one seen.")
    print(f"Control P2: OK (racha={res_p2['racha']}), P32: OK (racha={res_p32['racha']}, zonaC={len(p32_trail)}B, prosa145={len(prosa_145)}B)")

    # =========================================================================
    # TAREA 1: PRUEBA DE ABLACION DEL MODELO 436 TOKENS EN FAED
    # =========================================================================
    print("\n=== 1. ABLACION DEL MODELO 436 TOKENS EN FAED (N=2000) ===")
    toks_real, sobr_real = tokenizar_vic(faed, ("g", "i"))
    assert len(toks_real) == 436 and sobr_real == 0
    ic_real = calc_ic(toks_real)
    h1_real, h2_real, hcond_real, u_real, b_real = calc_entropias_tokens(toks_real)

    chars_base = list(faed)
    lens_perm = []
    sobr_perm = []
    exact_436_0 = 0
    zero_sobr = 0
    ics_all = []
    ics_436 = []
    h2_all = []
    hcond_all = []
    h2_436 = []
    hcond_436 = []

    for _ in range(N_PERM):
        rng.shuffle(chars_base)
        s_perm = "".join(chars_base)
        toks_p, sobr_p = tokenizar_vic(s_perm, ("g", "i"))
        lp = len(toks_p)
        lens_perm.append(lp)
        sobr_perm.append(sobr_p)
        if sobr_p == 0:
            zero_sobr += 1
        ic_p = calc_ic(toks_p)
        _, h2_p, hcond_p, _, _ = calc_entropias_tokens(toks_p)
        ics_all.append(ic_p)
        h2_all.append(h2_p)
        hcond_all.append(hcond_p)
        if lp == 436 and sobr_p == 0:
            exact_436_0 += 1
            ics_436.append(ic_p)
            h2_436.append(h2_p)
            hcond_436.append(hcond_p)

    def mean_std(arr):
        m = sum(arr) / len(arr)
        v = sum((x - m) ** 2 for x in arr) / len(arr)
        return m, math.sqrt(v)

    len_m, len_s = mean_std(lens_perm)
    ic_m, ic_s = mean_std(ics_all)
    h2_m, h2_s = mean_std(h2_all)
    hc_m, hc_s = mean_std(hcond_all)
    p_ic_ge = sum(1 for x in ics_all if x >= ic_real) / N_PERM
    p_h2_le = sum(1 for x in h2_all if x <= h2_real) / N_PERM
    p_hc_le = sum(1 for x in hcond_all if x <= hcond_real) / N_PERM
    z_ic = (ic_real - ic_m) / ic_s if ic_s > 0 else 0.0
    z_h2 = (h2_real - h2_m) / h2_s if h2_s > 0 else 0.0
    z_hc = (hcond_real - hc_m) / hc_s if hc_s > 0 else 0.0

    print(f"Real: len={len(toks_real)}, sobr={sobr_real}, unique={u_real}, IC={ic_real:.5f}, H1={h1_real:.4f}, H2_bigrams={h2_real:.4f}, H_cond={hcond_real:.4f}")
    print(f"Perm (N={N_PERM}): len={len_m:.2f}+/-{len_s:.2f} (min={min(lens_perm)}, max={max(lens_perm)})")
    print(f"  sobrantes==0: {zero_sobr}/{N_PERM} ({zero_sobr/N_PERM*100:.2f}%)")
    print(f"  len==436 y sobr==0: {exact_436_0}/{N_PERM} ({exact_436_0/N_PERM*100:.2f}%)")
    print(f"  IC perm: {ic_m:.5f} +/- {ic_s:.5f} (Z={z_ic:+.2f}, p(IC>=real)={p_ic_ge:.4f})")
    print(f"  H2_bigrams perm: {h2_m:.4f} +/- {h2_s:.4f} (Z={z_h2:+.2f}, p(H2<=real)={p_h2_le:.4f})")
    print(f"  H_cond perm: {hc_m:.4f} +/- {hc_s:.4f} (Z={z_hc:+.2f}, p(Hc<=real)={p_hc_le:.4f})")
    if ics_436:
        ic436_m, ic436_s = mean_std(ics_436)
        h2_436_m, h2_436_s = mean_std(h2_436)
        hc_436_m, hc_436_s = mean_std(hcond_436)
        print(f"  Subconjunto (len==436 & sobr==0, n={len(ics_436)}): IC={ic436_m:.5f}+/-{ic436_s:.5f}, H2={h2_436_m:.4f}+/-{h2_436_s:.4f}, H_cond={hc_436_m:.4f}+/-{hc_436_s:.4f}")

    # =========================================================================
    # TAREA 2: FAED COMO FLUJO DE DATOS / MASCARA (FRENTE B)
    # =========================================================================
    print("\n=== 2. FRENTE B: FAED COMO FLUJO DE DATOS / MASCARA ===")
    qg, qg_floor = load_quadgrams()
    candidatos_aes = {}  # label -> bytes
    buffers_inspect = []  # (label, bytes)

    def reg_buf(label: str, data: bytes, add_to_aes: bool = True):
        buffers_inspect.append((label, data))
        if add_to_aes and len(data) >= 2:
            candidatos_aes.setdefault(label, data)

    # Ordenes de mapeo de los 25 tokens a 0..24
    # 1. Orden de aparicion
    seen_app = []
    for t in toks_real:
        if t not in seen_app:
            seen_app.append(t)
    assert len(seen_app) == 25
    map_app = {t: i for i, t in enumerate(seen_app)}
    # 2. Alfabetico estricto
    alpha_toks = sorted(seen_app)
    map_alpha = {t: i for i, t in enumerate(alpha_toks)}
    # 3. Orden tablero canonico (fila0, g*, i*)
    board_toks = ["a", "b", "c", "d", "e", "f", "h"] + [f"g{c}" for c in "abcdefghi"] + [f"i{c}" for c in "abcdefghi"]
    map_board = {t: i for i, t in enumerate(board_toks)}
    # 4. Orden de frecuencia descendente (desempate alfabetico)
    cnt_tok = Counter(toks_real)
    freq_toks = [t for t, _ in sorted(cnt_tok.items(), key=lambda kv: (-kv[1], kv[0]))]
    map_freq = {t: i for i, t in enumerate(freq_toks)}

    token_maps = [
        ("app", map_app),
        ("alpha", map_alpha),
        ("board", map_board),
        ("freq", map_freq),
    ]

    # 2(i) Base-25 BigInt -> bytes (directo y reverso)
    print("--- 2(i) Base-25 BigInt (436 tokens) y Base-9 BigInt (538 y 570 chars) ---")
    for mname, mp in token_maps:
        vec_dir = [mp[t] for t in toks_real]
        vec_rev = vec_dir[::-1]
        vec_inv_val = [24 - v for v in vec_dir]
        for sname, vec in [("dir", vec_dir), ("rev", vec_rev), ("inv24", vec_inv_val)]:
            b = digits_to_bytes_base(vec, 25)
            reg_buf(f"b25_{mname}_{sname}", b)
            reg_buf(f"b25_{mname}_{sname}_le", b[::-1])

    # Tambien 538 chars iniciales y 570 chars en Base-9 BigInt (a..i -> 0..8)
    faed_538 = faed[:538]
    faed_570 = faed
    for tag_s, s_sub in [("faed538", faed_538), ("faed570", faed_570)]:
        c_s = Counter(s_sub)
        seen_s = []
        for ch in s_sub:
            if ch not in seen_s:
                seen_s.append(ch)
        s_maps = {
            "alpha": {c: i for i, c in enumerate(sorted(seen_s))},
            "app": {c: i for i, c in enumerate(seen_s)},
            "freq": {c: i for i, c in enumerate([k for k, _ in sorted(c_s.items(), key=lambda kv: (-kv[1], kv[0]))])},
        }
        for mn, mp in s_maps.items():
            v_dir = [mp[c] for c in s_sub]
            for sn, vv in [("dir", v_dir), ("rev", v_dir[::-1])]:
                b9 = digits_to_bytes_base(vv, 9)
                reg_buf(f"b9_{tag_s}_{mn}_{sn}", b9)
                reg_buf(f"b9_{tag_s}_{mn}_{sn}_le", b9[::-1])

    # 2(ii) Pares (fila, col) en 5x5
    print("--- 2(ii) Pares (fila, col) en 5x5 ---")
    for mname, mp in token_maps:
        vec = [mp[t] for t in toks_real]
        rows = [v // 5 for v in vec]
        cols = [v % 5 for v in vec]
        # Base-5 BigInt de filas, cols, intercalado y concatenado
        reg_buf(f"rc5_rows_{mname}", digits_to_bytes_base(rows, 5))
        reg_buf(f"rc5_cols_{mname}", digits_to_bytes_base(cols, 5))
        inter_rc = []
        for r, c in zip(rows, cols):
            inter_rc.extend([r, c])
        reg_buf(f"rc5_inter_{mname}", digits_to_bytes_base(inter_rc, 5))
        reg_buf(f"rc5_concat_{mname}", digits_to_bytes_base(rows + cols, 5))
        # Matriz 5x5 de conteos de visitas
        mat5 = [[0] * 5 for _ in range(5)]
        for r, c in zip(rows, cols):
            mat5[r][c] += 1
        flat_mat5 = bytes(x for row in mat5 for x in row)
        reg_buf(f"mat5x5_counts_{mname}", flat_mat5)

    # 2(iii) Indices / XOR / desplazamiento modular contra p32_trail (436 B) y monologo (1539 B)
    print("--- 2(iii) Cruce contra p32_trail (436 B) y monologo del Arquitecto (1539 B) ---")
    mono_ascii = monologo_txt.encode("ascii")
    mono_raw = zona_b_raw  # 1539 B cifrados de Zona B

    for mname, mp in token_maps:
        vec = [mp[t] for t in toks_real]  # len 436, 0..24
        # Contra p32_trail (436 B)
        x_p32 = bytes(b ^ v for b, v in zip(p32_trail, vec))
        add_p32 = bytes((b + v) % 256 for b, v in zip(p32_trail, vec))
        sub_p32 = bytes((b - v) % 256 for b, v in zip(p32_trail, vec))
        asc_add_p32 = bytes(32 + ((b - 32 + v) % 95) if 32 <= b <= 126 else b for b, v in zip(p32_trail, vec))
        asc_sub_p32 = bytes(32 + ((b - 32 - v) % 95) if 32 <= b <= 126 else b for b, v in zip(p32_trail, vec))
        reg_buf(f"p32_xor_{mname}", x_p32)
        reg_buf(f"p32_add_{mname}", add_p32)
        reg_buf(f"p32_sub_{mname}", sub_p32)
        reg_buf(f"p32_asc_add_{mname}", asc_add_p32)
        reg_buf(f"p32_asc_sub_{mname}", asc_sub_p32)

        # Mascara por escapes vs directos en p32_trail
        if mname == "app":
            p32_dir_only = bytes(b for b, t in zip(p32_trail, toks_real) if len(t) == 1)
            p32_esc_only = bytes(b for b, t in zip(p32_trail, toks_real) if len(t) == 2)
            reg_buf("p32_mask_direct302", p32_dir_only)
            reg_buf("p32_mask_escape134", p32_esc_only)

        # Indexado acumulativo sobre p32_trail (436 B)
        pos = 0
        idx_p32_step = []
        for v in vec:
            pos = (pos + v + 1) % 436
            idx_p32_step.append(p32_trail[pos])
        reg_buf(f"p32_idxstep_{mname}", bytes(idx_p32_step))

        # Contra monologo ASCII (1539 B) y Zona B cruda (1539 B)
        for mtag, mbuf in [("monoAsc", mono_ascii), ("zonaB", mono_raw)]:
            # Paso acumulativo de 436 tokens en 1539 B
            pos0 = 0
            pos1 = 0
            ext0 = []
            ext1 = []
            for v in vec:
                pos0 = (pos0 + v) % 1539
                pos1 = (pos1 + v + 1) % 1539
                ext0.append(mbuf[pos0])
                ext1.append(mbuf[pos1])
            reg_buf(f"{mtag}_idx0_{mname}", bytes(ext0))
            reg_buf(f"{mtag}_idx1_{mname}", bytes(ext1))

            # XOR / mod256 ciclico (1539 B)
            reg_buf(f"{mtag}_xor_cyc_{mname}", bytes(mbuf[i] ^ vec[i % 436] for i in range(1539)))
            reg_buf(f"{mtag}_sub_cyc_{mname}", bytes((mbuf[i] - vec[i % 436]) % 256 for i in range(1539)))
            reg_buf(f"{mtag}_add_cyc_{mname}", bytes((mbuf[i] + vec[i % 436]) % 256 for i in range(1539)))

        # Desplazamiento Beaufort/Vigenere mod 26 sobre monologo ASCII (a..z)
        sh_sub26 = bytes(ord("a") + ((mbuf_b - ord("a") - vec[i % 436]) % 26) for i, mbuf_b in enumerate(mono_ascii))
        sh_add26 = bytes(ord("a") + ((mbuf_b - ord("a") + vec[i % 436]) % 26) for i, mbuf_b in enumerate(mono_ascii))
        reg_buf(f"monoAsc_sub26_{mname}", sh_sub26)
        reg_buf(f"monoAsc_add26_{mname}", sh_add26)

    # Tambien 538 y 570 chars (a=0..8 y a=1..9) contra p32_trail y monologo
    v570_08 = [ord(c) - ord("a") for c in faed_570]
    v538_08 = [ord(c) - ord("a") for c in faed_538]
    for tag_c, vc in [("faed570", v570_08), ("faed538", v538_08)]:
        L = len(vc)
        # Primeros 436 de faed vs p32_trail
        reg_buf(f"p32_xor_{tag_c}_head", bytes(b ^ v for b, v in zip(p32_trail, vc[:436])))
        reg_buf(f"p32_sub_{tag_c}_head", bytes((b - v) % 256 for b, v in zip(p32_trail, vc[:436])))
        # Paso acumulativo en monologo 1539 B
        pos = 0
        ext = []
        for v in vc:
            pos = (pos + v + 1) % 1539
            ext.append(mono_ascii[pos])
        reg_buf(f"monoAsc_idx1_{tag_c}", bytes(ext))
        # Mod 26 ciclico en 1539 B
        reg_buf(f"monoAsc_sub26_{tag_c}", bytes(ord("a") + ((mono_ascii[i] - ord("a") - vc[i % L]) % 26) for i in range(1539)))
        # Bytes 0..1538 con stride=1 del bloque 538/570 en monologo[:L]
        reg_buf(f"monoAsc_head_xor_{tag_c}", bytes(mono_ascii[i] ^ vc[i] for i in range(L)))
        reg_buf(f"zonaB_head_xor_{tag_c}", bytes(zona_b_raw[i] ^ vc[i] for i in range(L)))

    # 2(iv) Solver LSB-a-MSB en Base-10 con EBCDIC cp1141 (cp273) y Base64
    print("--- 2(iv) Solver LSB-a-MSB en Base-10 (EBCDIC cp1141 y Base64) ---")
    b64_set = set(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")
    eb_full, eb_strict = make_ebcdic_cp1141_allowed_sets()
    ascii_alnum = set(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 ")

    # Control positivo del solver LSB-a-MSB sobre cfob ("thispassword")
    cfob_str = "cfobfdhgdobdgooiigdocdaoofidh"
    sols_cfob, nodes_cfob = solve_base10_lsb_to_msb(cfob_str, ascii_alnum, allow_pad_eq_at_lsb=False, max_solutions=10)
    cfob_decoded_list = [raw.decode("ascii", errors="ignore") for _, raw in sols_cfob]
    assert "thispassword" in cfob_decoded_list, f"Control LSB-a-MSB cfob fallo: {cfob_decoded_list}"
    print(f"  [CONTROL LSB-a-MSB] cfob -> 'thispassword' VERIFICADO (nodos={nodes_cfob}, sols={len(sols_cfob)})")

    lsb_summary = []
    for target_name, target_s in [
        ("faed570_dir", faed_570),
        ("faed570_rev", faed_570[::-1]),
        ("faed538_dir", faed_538),
        ("faed538_rev", faed_538[::-1]),
    ]:
        for alpha_name, aset, pad_eq in [
            ("Base64", b64_set, True),
            ("EBCDIC_cp1141_full", eb_full, False),
            ("EBCDIC_cp1141_strict", eb_strict, False),
        ]:
            sols, nodes = solve_base10_lsb_to_msb(target_s, aset, allow_pad_eq_at_lsb=pad_eq, max_solutions=10)
            lsb_summary.append((target_name, alpha_name, len(sols), nodes))
            print(f"  {target_name:12s} | {alpha_name:20s} -> sols={len(sols)} (nodos={nodes})")
            for idx_s, (mp, raw_b) in enumerate(sols):
                reg_buf(f"lsb_{target_name}_{alpha_name}_{idx_s}", raw_b)

    # =========================================================================
    # TAREA 3: SECTOR 2 AISLADO (145 TOKENS = 5x29) VS PROSA 145 B
    # =========================================================================
    print("\n=== 3. SECTOR 2 (145 TOKENS = 5x29) VS PROSA 145 B ===")
    s2_toks = toks_real[157:302]
    assert len(s2_toks) == 145
    cfob_29 = "cfobfdhgdobdgooiigdocdaoofidh"
    hint_29 = "ourfirsthintisyourlastcommand"
    assert len(cfob_29) == 29 and len(hint_29) == 29

    # Transposiciones 5x29 y 29x5 de s2_toks
    def transp_read_cols(seq, rows, cols):
        # Escribir por filas (rows x cols), leer por columnas
        return [seq[r * cols + c] for c in range(cols) for r in range(rows)]

    s2_5x29_cols = transp_read_cols(s2_toks, 5, 29)
    s2_29x5_cols = transp_read_cols(s2_toks, 29, 5)
    print(f"  Sector 2 original IC={calc_ic(s2_toks):.5f} | unique={len(set(s2_toks))}")
    print(f"  Transp 5x29->cols H_cond={calc_entropias_tokens(s2_5x29_cols)[2]:.4f}")
    print(f"  Transp 29x5->cols H_cond={calc_entropias_tokens(s2_29x5_cols)[2]:.4f}")

    # Ordenes de columnas de 29 elementos usando cfob_29 y hint_29
    col_perm_cfob = sorted(range(29), key=lambda i: (cfob_29[i], i))
    col_perm_hint = sorted(range(29), key=lambda i: (hint_29[i], i))
    cfob_digits_29 = [0 if c == "o" else (ord(c) - ord("a") + 1) for c in cfob_29]
    hint_a0z25_29 = [ord(c) - ord("a") for c in hint_29]

    def apply_keyed_col_transp(seq, rows, cols, perm):
        # Escribir por filas, leer columnas segun perm
        out_cols = [seq[r * cols + c] for c in perm for r in range(rows)]
        # Tambien lectura por filas reordenadas en columnas
        out_rows = [seq[r * cols + c] for r in range(rows) for c in perm]
        return out_cols, out_rows

    s2_key_cfob_c, s2_key_cfob_r = apply_keyed_col_transp(s2_toks, 5, 29, col_perm_cfob)
    s2_key_hint_c, s2_key_hint_r = apply_keyed_col_transp(s2_toks, 5, 29, col_perm_hint)

    # Representaciones numericas de Sector 2 y variantes transpuestas
    s2_variants = [
        ("s2_dir", s2_toks),
        ("s2_5x29c", s2_5x29_cols),
        ("s2_29x5c", s2_29x5_cols),
        ("s2_cfob_c", s2_key_cfob_c),
        ("s2_cfob_r", s2_key_cfob_r),
        ("s2_hint_c", s2_key_hint_c),
        ("s2_hint_r", s2_key_hint_r),
    ]

    for mname, mp in token_maps:
        for vname, stok in s2_variants:
            s2_v = [mp[t] for t in stok]  # 0..24, len 145
            # Base-25 BigInt de Sector 2
            reg_buf(f"s2_b25_{vname}_{mname}", digits_to_bytes_base(s2_v, 25))

            # Cruce con prosa_145 (145 bytes)
            reg_buf(f"s2_prosa_xor_{vname}_{mname}", bytes(b ^ v for b, v in zip(prosa_145, s2_v)))
            reg_buf(f"s2_prosa_sub_{vname}_{mname}", bytes((b - v) % 256 for b, v in zip(prosa_145, s2_v)))
            reg_buf(f"s2_prosa_add_{vname}_{mname}", bytes((b + v) % 256 for b, v in zip(prosa_145, s2_v)))
            reg_buf(f"s2_prosa_asc_sub_{vname}_{mname}", bytes(32 + ((b - 32 - v) % 95) for b, v in zip(prosa_145, s2_v)))

            # Acoplamiento con cfob_29 (5x29) y hint_29 (5x29)
            reg_buf(f"s2_cfob_sub26_{vname}_{mname}", bytes(ord("a") + ((v - cfob_digits_29[i % 29]) % 26) for i, v in enumerate(s2_v)))
            reg_buf(f"s2_cfob_add26_{vname}_{mname}", bytes(ord("a") + ((v + cfob_digits_29[i % 29]) % 26) for i, v in enumerate(s2_v)))
            reg_buf(f"s2_hint_sub26_{vname}_{mname}", bytes(ord("a") + ((v - hint_a0z25_29[i % 29]) % 26) for i, v in enumerate(s2_v)))
            reg_buf(f"s2_hint_add26_{vname}_{mname}", bytes(ord("a") + ((v + hint_a0z25_29[i % 29]) % 26) for i, v in enumerate(s2_v)))
            reg_buf(f"s2_hint_xor_{vname}_{mname}", bytes(ord(hint_29[i % 29]) ^ v for i, v in enumerate(s2_v)))

            # Reduccion de las 5 filas de 29 -> 29 bytes (suma/XOR por columna)
            if vname == "s2_dir":
                col_sum26 = bytes(ord("a") + (sum(s2_v[r * 29 + c] for r in range(5)) % 26) for c in range(29))
                col_xor = bytes(s2_v[c] ^ s2_v[29 + c] ^ s2_v[58 + c] ^ s2_v[87 + c] ^ s2_v[116 + c] for c in range(29))
                reg_buf(f"s2_colsum26_{mname}", col_sum26)
                reg_buf(f"s2_colxor_hint_{mname}", bytes(ord("a") + ((ord(hint_29[c]) - ord("a") ^ col_xor[c]) % 26) for c in range(29)))
                reg_buf(f"s2_colxor_cfob_{mname}", bytes(x ^ ord(cfob_29[c]) for x, c in zip(col_xor, range(29))))

    # Transposiciones 5x29 / 29x5 de prosa_145 y cruce con cfob / hint_29
    prosa_5x29c = bytes(transp_read_cols(list(prosa_145), 5, 29))
    prosa_29x5c = bytes(transp_read_cols(list(prosa_145), 29, 5))
    reg_buf("prosa_5x29c", prosa_5x29c)
    reg_buf("prosa_29x5c", prosa_29x5c)
    reg_buf("prosa_xor_hint", bytes(prosa_145[i] ^ ord(hint_29[i % 29]) for i in range(145)))
    reg_buf("prosa_xor_cfob", bytes(prosa_145[i] ^ ord(cfob_29[i % 29]) for i in range(145)))
    # Extraer bytes de prosa_145 donde s2_toks pertenece a Row 0 (directo, len=1) o escape (len=2)
    reg_buf("prosa_mask_s2_direct", bytes(b for b, t in zip(prosa_145, s2_toks) if len(t) == 1))
    reg_buf("prosa_mask_s2_escape", bytes(b for b, t in zip(prosa_145, s2_toks) if len(t) == 2))
    # Mascara de prosa_145 en posiciones 'o' de cfob_29 (repetido 5x29)
    reg_buf("prosa_mask_cfob_o", bytes(prosa_145[i] for i in range(145) if cfob_29[i % 29] == "o"))
    reg_buf("prosa_mask_hint_o", bytes(prosa_145[i] for i in range(145) if hint_29[i % 29] == "o"))

    # Inspeccion de calidad textual sobre todos los buffers generados
    metrics = [check_text_metrics(buf, lbl, qg, qg_floor) for lbl, buf in buffers_inspect]
    top_racha_asc = sorted(metrics, key=lambda x: (-x["racha_asc"], -x["ratio_asc"]))[:5]
    top_racha_eb = sorted(metrics, key=lambda x: (-x["racha_eb"], -x["ratio_eb"]))[:5]
    top_qg = sorted([m for m in metrics if m["qg"] > -90], key=lambda x: -x["qg"])[:5]
    print("\nTop buffers por racha ASCII:")
    for m in top_racha_asc:
        print(f"  {m['label']:34s} len={m['len']:4d} racha={m['racha_asc']:3d} ratio={m['ratio_asc']:.2f} ent={m['ent']:.2f}")
    print("Top buffers por racha EBCDIC cp273/cp1141:")
    for m in top_racha_eb:
        print(f"  {m['label']:34s} len={m['len']:4d} racha_eb={m['racha_eb']:3d} ratio_eb={m['ratio_eb']:.2f}")
    if top_qg:
        print("Top buffers por quadgrams:")
        for m in top_qg:
            print(f"  {m['label']:34s} qg={m['qg']:.3f} racha={m['racha_asc']}")

    # =========================================================================
    # TAREA 4: EVALUACION CRIPTOGRAFICA EN GSMG_ORACLE.PY
    # =========================================================================
    print("\n=== 4. EVALUACION EN GSMG_ORACLE (3 CANDADOS + SECP256K1) ===")
    # Deduplicar por payload exacto de bytes para evitar trabajo redundante
    unique_payloads = {}
    for lbl, b in candidatos_aes.items():
        if b not in unique_payloads:
            unique_payloads[b] = lbl
        # Tambien agregar representacion hex si no es ya ASCII puro corto/largo relevante
        hx_b = b.hex().encode("ascii")
        if len(b) <= 64 and hx_b not in unique_payloads:
            unique_payloads[hx_b] = f"{lbl}_hex"

    print(f"Buffers generados: {len(buffers_inspect)} | Payloads unicos a evaluar: {len(unique_payloads)}")

    evals_aes = 0
    evals_secp = 0
    hits_aes = []
    hits_secp = []

    for b_cand, lbl in unique_payloads.items():
        # Chequeo secp256k1 sobre ventanas de 32 B del buffer crudo
        if len(b_cand) >= 32:
            if len(b_cand) <= 64:
                offsets = list(range(len(b_cand) - 31))
            else:
                offsets = sorted(set([0, len(b_cand) - 32] + list(range(0, len(b_cand) - 31, 32))))
            for off in offsets:
                evals_secp += 1
                is_p, wname = gsmg_oracle.check_secp256k1_privkey(b_cand[off:off + 32])
                if is_p:
                    hits_secp.append((lbl, f"raw_off_{off}", wname))
                    print(f"  [SECP HIT RAW] {lbl} off={off} -> {wname}")

        # Chequeo secp256k1 sobre sha256(b_cand).digest()
        h_raw = hashlib.sha256(b_cand).digest()
        evals_secp += 1
        is_p, wname = gsmg_oracle.check_secp256k1_privkey(h_raw)
        if is_p:
            hits_secp.append((lbl, "sha256_digest", wname))
            print(f"  [SECP HIT SHA256] {lbl} -> {wname}")

        # Evaluar passphrases: crudo y hex(sha256)
        h_hex = hashlib.sha256(b_cand).hexdigest().encode("ascii")
        for pw_tipo, pw in [("raw", b_cand), ("sha256_hex", h_hex)]:
            for cname, ct_bytes in candados_3:
                for md_algo in ("sha256", "md5"):
                    evals_aes += 1
                    res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw, md=md_algo)
                    if res is not None:
                        hits_aes.append((lbl, pw_tipo, cname, md_algo, res.get("tipo"), res.get("racha"), res.get("entropia")))
                        print(f"  [AES HIT] {lbl} ({pw_tipo}) en {cname} [{md_algo}] -> {res.get('tipo')} racha={res.get('racha')} ent={res.get('entropia')}")

    elapsed = time.time() - t0
    print(f"\nResumen final en {elapsed:.2f}s:")
    print(f"  Payloads unicos: {len(unique_payloads)}")
    print(f"  Evaluaciones AES (3 candados x 2 KDF x 2 formatos): {evals_aes}")
    print(f"  Evaluaciones secp256k1 (ventanas 32B + sha256): {evals_secp}")
    print(f"  Hits AES: {len(hits_aes)} | Hits secp256k1: {len(hits_secp)}")


if __name__ == "__main__":
    main()
