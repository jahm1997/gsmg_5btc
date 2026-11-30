#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Auditoria matematica de dbbi, "matrixsumlist" (7 bits), operador matrixsumlist en el oraculo
y modelos generativos hacia adelante (divmod / bases mixtas / gramatica prefijo-sufijo).
"""

import os
import sys
import json
import math
import time
import random
import hashlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

REPO_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, REPO_DIR)
import gsmg_oracle as oracle


def load_data():
    with open(os.path.join(REPO_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    dbbi = bloques["dbbi"]
    faed = bloques["faed"]
    assert len(dbbi) == 91
    assert len(faed) == 570
    return dbbi, faed


# ---------------------------------------------------------------------------
# TAREA 2: Relacion exacta dbbi (91 = 7x13) vs "matrixsumlist" en ASCII 7 bits
# ---------------------------------------------------------------------------
def build_matrixsumlist_orientations():
    s = "matrixsumlist"
    assert len(s) == 13
    orientations = []
    for layout in ("7x13", "13x7"):
        for char_dir in ("fwd", "rev"):
            chars = s if char_dir == "fwd" else s[::-1]
            for bit_dir in ("MSB", "LSB"):
                char_bits = []
                for ch in chars:
                    b = f"{ord(ch):07b}"
                    if bit_dir == "LSB":
                        b = b[::-1]
                    char_bits.append([int(x) for x in b])
                if layout == "7x13":
                    # 7 filas (bits 0..6) x 13 columnas (caracteres 0..12), orden fila-mayor
                    flat = [char_bits[c][r] for r in range(7) for c in range(13)]
                else:
                    # 13 filas (caracteres 0..12) x 7 columnas (bits 0..6), orden fila-mayor
                    flat = [char_bits[c][r] for c in range(13) for r in range(7)]
                assert len(flat) == 91
                assert sum(flat) == 56
                orientations.append((f"{layout}|{char_dir}|{bit_dir}", flat))
    return orientations


def comb(n, k):
    return math.comb(n, k)


def hypergeom_p_ge(N, K, n, k_obs):
    denom = comb(N, n)
    p = 0.0
    for k in range(k_obs, min(K, n) + 1):
        p += comb(K, k) * comb(N - K, n - k) / denom
    return p


def task2_matrixsumlist_alignment(dbbi):
    print("=" * 78)
    print("TAREA 2: DBBI ({b,g}=0, resto=1) VS 'matrixsumlist' 7-BIT (8 ORIENTACIONES)")
    print("=" * 78)
    d_vec = [0 if c in ("b", "g") else 1 for c in dbbi]
    n0 = d_vec.count(0)
    n1 = d_vec.count(1)
    assert n0 == 35 and n1 == 56

    orientations = build_matrixsumlist_orientations()
    # Valor esperado de coincidencias bajo permutacion aleatoria:
    # Sea X = solapamiento de ceros ~ Hipergeom(N=91, K=35, n=35).
    # E[X] = 35*35/91 = 13.4615; matches = 2*X + 21 -> E[matches] = 2*13.4615 + 21 = 47.9231
    exp_matches = 2 * (35 * 35 / 91.0) + 21.0

    # Barajados Monte Carlo (10,000)
    rng = random.Random(20261125)
    n_shuf = 10000
    shuf_matches = [[] for _ in range(len(orientations))]
    shuf_max = []
    vec = list(d_vec)
    for _ in range(n_shuf):
        rng.shuffle(vec)
        mx = 0
        for idx, (_, m_vec) in enumerate(orientations):
            m = sum(1 for a, b in zip(vec, m_vec) if a == b)
            shuf_matches[idx].append(m)
            if m > mx:
                mx = m
        shuf_max.append(mx)

    results = []
    obs_max = 0
    for idx, (label, m_vec) in enumerate(orientations):
        matches = sum(1 for a, b in zip(d_vec, m_vec) if a == b)
        zeros_ov = sum(1 for a, b in zip(d_vec, m_vec) if a == 0 and b == 0)
        ones_ov = sum(1 for a, b in zip(d_vec, m_vec) if a == 1 and b == 1)
        if matches > obs_max:
            obs_max = matches
        dist = shuf_matches[idx]
        p_ge = sum(1 for x in dist if x >= matches) / n_shuf
        p_le = sum(1 for x in dist if x <= matches) / n_shuf
        p_two = sum(1 for x in dist if abs(x - exp_matches) >= abs(matches - exp_matches) - 1e-12) / n_shuf
        p_exact_ge = hypergeom_p_ge(91, 35, 35, zeros_ov)
        results.append((label, matches, zeros_ov, ones_ov, p_ge, p_le, p_two, p_exact_ge))
        print(
            f"  {label:18s} | match={matches:2d}/91 (0-ov={zeros_ov:2d}/35, 1-ov={ones_ov:2d}/56) "
            f"| p_ge={p_ge:.4f} p_two={p_two:.4f} p_hyper_ge={p_exact_ge:.4f}"
        )

    p_global_max = sum(1 for x in shuf_max if x >= obs_max) / n_shuf
    print(f"  Esperado bajo azar: {exp_matches:.2f}/91 | Max observado={obs_max}/91 | p_global_max(8 orient)={p_global_max:.4f}")
    return results, p_global_max, obs_max


# ---------------------------------------------------------------------------
# TAREA 3: Operador literal matrixsumlist sobre dbbi y faed + Oraculo AES
# ---------------------------------------------------------------------------
def is_prime(n):
    if n < 2:
        return False
    for d in range(2, int(n ** 0.5) + 1):
        if n % d == 0:
            return False
    return True


def matrix_sum_candidates(name, seq, rows, cols):
    assert len(seq) == rows * cols
    cands = {}
    for offset_name, off in (("0_8", 0), ("1_9", 1)):
        grid = [[(ord(seq[r * cols + c]) - 97 + off) for c in range(cols)] for r in range(rows)]
        r_sums = [sum(grid[r]) for r in range(rows)]
        c_sums = [sum(grid[r][c] for r in range(rows)) for c in range(cols)]

        p_2_13_idx = [p - 1 for p in (2, 3, 5, 7, 11, 13) if p <= cols]
        p_all_idx = [p - 1 for p in range(2, cols + 1) if is_prime(p)]

        pc_2_13 = [c_sums[c] for c in p_2_13_idx]
        rp_2_13 = [sum(grid[r][c] for c in p_2_13_idx) for r in range(rows)]

        pc_all = [c_sums[c] for c in p_all_idx]
        rp_all = [sum(grid[r][c] for c in p_all_idx) for r in range(rows)]

        lists = {
            "row": r_sums,
            "col": c_sums,
            "row+col": r_sums + c_sums,
            "col+row": c_sums + r_sums,
            "p2_13_col": pc_2_13,
            "p2_13_row": rp_2_13,
            "p2_13_row+col": rp_2_13 + pc_2_13,
            "row_mod2": [x % 2 for x in r_sums],
            "col_mod2": [x % 2 for x in c_sums],
            "row+col_mod2": [x % 2 for x in (r_sums + c_sums)],
            "p2_13_col_mod2": [x % 2 for x in pc_2_13],
            "p2_13_row_mod2": [x % 2 for x in rp_2_13],
        }
        if p_all_idx != p_2_13_idx:
            lists["pall_col"] = pc_all
            lists["pall_row"] = rp_all
            lists["pall_col_mod2"] = [x % 2 for x in pc_all]

        for l_name, lst in lists.items():
            tag = f"{name}_{rows}x{cols}_{offset_name}_{l_name}"
            s_cat = "".join(str(x) for x in lst)
            cands.setdefault(s_cat, tag)
            if "mod2" in l_name and 1 <= len(s_cat) <= 128:
                s_dec = str(int(s_cat, 2))
                cands.setdefault(s_dec, tag + "_dec")
            elif "mod2" not in l_name and len(lst) <= 20:
                s_comma = ",".join(str(x) for x in lst)
                cands.setdefault(s_comma, tag + "_comma")
    return cands


def verify_positive_controls():
    with open(os.path.join(REPO_DIR, "ct_phase2.txt"), "rb") as f:
        import base64
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = oracle.evaluar_candidato_aes(ct_p2, pw_p2, md="sha256")
    assert res_p2 and res_p2["valido"] and res_p2["tipo"] == "ASCII_TEXT"

    with open(os.path.join(REPO_DIR, "ct_phase32.txt"), "rb") as f:
        ct_p32 = base64.b64decode(b"".join(f.read().split()))
    pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
    res_p32 = oracle.evaluar_candidato_aes(ct_p32, pw_p32, md="sha256")
    assert res_p32 and res_p32["valido"] and res_p32["tipo"] == "ASCII_TEXT"
    print(f"[+] Control positivo OK: phase2 racha={res_p2['racha']}, phase32 racha={res_p32['racha']}")


def _oracle_worker(chunk):
    sys.path.insert(0, REPO_DIR)
    import gsmg_oracle as w_oracle
    candados = w_oracle.cargar_4_candados(REPO_DIR)
    targets = (
        ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
        ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
        ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
    )
    ops = 0
    hits_real = []
    low_ent = []
    for h_bytes, raw_s, tag in chunk:
        for ct_name, ct_raw in targets:
            ops += 1
            res = w_oracle.evaluar_candidato_aes(ct_raw, h_bytes, md="sha256")
            if res:
                tipo = res.get("tipo", "")
                if tipo in ("SECP256K1_HIT", "ASCII_TEXT", "EBCDIC_CP037_TEXT", "EBCDIC_CP500_TEXT"):
                    hits_real.append((ct_name, tipo, tag, raw_s, res))
                else:
                    low_ent.append((ct_name, tipo, res.get("entropia", 0.0), tag))
    return ops, hits_real, low_ent


def task3_oracle_matrixsumlist(dbbi, faed):
    print("\n" + "=" * 78)
    print("TAREA 3: OPERADOR LITERAL MATRIXSUMLIST EN DBBI Y FAED + INYECCION EN ORACULO")
    print("=" * 78)
    verify_positive_controls()

    msl_map = {}
    specs = [
        ("dbbi", dbbi, 7, 13),
        ("faed", faed, 6, 95),
        ("faed", faed, 10, 57),
        ("faed", faed, 15, 38),
        ("faed", faed, 19, 30),
        ("faed546", faed[:546], 6, 91),
        ("faed546", faed[:546], 42, 13),
    ]
    for name, seq, r, c in specs:
        sub = matrix_sum_candidates(name, seq, r, c)
        for val, tag in sub.items():
            msl_map.setdefault(val, tag)

    print(f"[+] Cadenas matrixsumlist unicas extraidas: {len(msl_map)}")

    MSL_ORIG = "6108766549978798108108736759668"
    recipe_strings = {}
    for msl_val, tag in msl_map.items():
        for sep in ("", " "):
            templates = [
                f"479484{sep}{msl_val}{sep}ciaobellao",
                f"479484{sep}{msl_val}{sep}ciaobellao{sep}thispassword",
                f"479484{sep}{msl_val}{sep}ciaobellao{sep}enter",
                f"479484{sep}{msl_val}{sep}ciaobellao{sep}thispassword{sep}enter",
                f"yellowblueprimes{sep}{msl_val}{sep}lastwordsbeforearchichoice",
                f"yellowblueprimes{sep}{msl_val}{sep}lastwordsbeforearchichoice{sep}thispassword",
                f"yellowblueprimes{sep}{msl_val}{sep}lastwordsbeforearchichoice{sep}enter",
                f"479484{sep}{msl_val}{sep}thispassword{sep}enter",
                # Complemento manteniendo 6108766549978798108108736759668
                f"479484{sep}{MSL_ORIG}{sep}ciaobellao{sep}{msl_val}",
                f"yellowblueprimes{sep}{MSL_ORIG}{sep}lastwordsbeforearchichoice{sep}{msl_val}",
                f"479484{sep}{MSL_ORIG}{sep}ciaobellao{sep}{msl_val}{sep}thispassword",
                f"479484{sep}{MSL_ORIG}{sep}ciaobellao{sep}{msl_val}{sep}enter",
                f"479484{sep}{MSL_ORIG}{sep}thispassword{sep}enter{sep}{msl_val}",
                # Directos y terminal
                f"{msl_val}",
                f"{msl_val}{sep}thispassword",
                f"thispassword{sep}{msl_val}",
                f"{msl_val}{sep}enter",
            ]
            for s in templates:
                recipe_strings.setdefault(s, tag)

    unique_hashes = {}
    for s, tag in recipe_strings.items():
        h = hashlib.sha256(s.encode("utf-8")).hexdigest().encode("ascii")
        unique_hashes.setdefault(h, (s, tag))

    items = [(h_bytes, raw_s, tag) for h_bytes, (raw_s, tag) in unique_hashes.items()]
    print(f"[+] Recetas unicas (string): {len(recipe_strings)} | hex(sha256) unicos: {len(items)}")

    n_workers = min(16, os.cpu_count() or 4)
    chunk_size = max(1, math.ceil(len(items) / n_workers))
    chunks = [items[i:i + chunk_size] for i in range(0, len(items), chunk_size)]
    print(f"[+] Lanzando {len(chunks)} chunks en {n_workers} workers...")

    t0 = time.time()
    ops = 0
    hits_real = []
    low_ent_collisions = []
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for w_ops, w_hits, w_low in ex.map(_oracle_worker, chunks):
            ops += w_ops
            hits_real.extend(w_hits)
            low_ent_collisions.extend(w_low)
    dt = time.time() - t0
    print(f"[+] Operaciones AES-256-CBC (KDF sha256): {ops} en {dt:.2f}s")
    print(f"[+] Hits reales (SECP256K1 / ASCII>=24 / EBCDIC>=24): {len(hits_real)}")
    print(f"[+] Colisiones aleatorias de baja entropia (auditadas): {len(low_ent_collisions)}")
    for h in hits_real[:10]:
        print("  !!! HIT REAL:", h)
    return len(msl_map), len(unique_hashes), ops, len(hits_real), len(low_ent_collisions)


# ---------------------------------------------------------------------------
# TAREA 4: Estructura de bigrams en dbbi y modelos generativos hacia adelante
# ---------------------------------------------------------------------------
def inspect_dbbi_transitions(dbbi):
    print("\n" + "=" * 78)
    print("TAREA 4A: ANATOMIA EXACTA DE TRANSICIONES EN DBBI (9x9 Y PARIDAD)")
    print("=" * 78)
    alph = "abcdefghi"
    ef = set("ef")
    acdi = set("acdi")

    all_bg = Counter(dbbi[i:i+2] for i in range(len(dbbi) - 1))
    even_odd = Counter(dbbi[i:i+2] for i in range(0, len(dbbi) - 1, 2))
    odd_even = Counter(dbbi[i:i+2] for i in range(1, len(dbbi) - 1, 2))

    # Conteo por posicion par vs impar
    pos_even = Counter(dbbi[0::2])
    pos_odd = Counter(dbbi[1::2])
    print(f"  Frecuencias indice PAR   (n=46): {dict(sorted(pos_even.items()))}")
    print(f"  Frecuencias indice IMPAR (n=45): {dict(sorted(pos_odd.items()))}")

    # Violaciones {a,c,d,i} -> {e,f}
    v_all = sum(c for bg, c in all_bg.items() if bg[0] in acdi and bg[1] in ef)
    v_eo = sum(c for bg, c in even_odd.items() if bg[0] in acdi and bg[1] in ef)
    v_oe = sum(c for bg, c in odd_even.items() if bg[0] in acdi and bg[1] in ef)
    print(f"  Transiciones {{a,c,d,i}} -> {{e,f}}: total={v_all}/90, par->impar={v_eo}/45, impar->par={v_oe}/45")

    # Matriz de transicion 9x9
    print("  Matriz 9x9 de bigramas (fila=prev, col=curr):")
    header = "    " + " ".join(f"{c:>2s}" for c in alph)
    print(header)
    for r in alph:
        row_str = " ".join(f"{all_bg[r+c]:2d}" for c in alph)
        print(f"  {r}: {row_str}")

    # Vecinos derechos de {e,f} y de {a,c,d,i}
    right_ef = Counter(dbbi[i+1] for i in range(len(dbbi)-1) if dbbi[i] in ef)
    right_acdi = Counter(dbbi[i+1] for i in range(len(dbbi)-1) if dbbi[i] in acdi)
    print(f"  Vecinos derechos de {{e,f}}    : {dict(sorted(right_ef.items()))}")
    print(f"  Vecinos derechos de {{a,c,d,i}}: {dict(sorted(right_acdi.items()))}")


def test_divmod_models():
    print("\n" + "=" * 78)
    print("TAREA 4B: BARRIDO DE MODELOS DIVMOD(BYTE - SHIFT, K) (K=5..16, ASCII & CP1141)")
    print("=" * 78)
    # Conjuntos de caracteres fuente realistas
    charsets = {
        "ascii_print": "".join(chr(i) for i in range(32, 127)),
        "ascii_lower_sp": "abcdefghijklmnopqrstuvwxyz ",
        "ascii_alnum_sp": "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ",
        "ascii_hex": "0123456789abcdef",
    }
    encodings = ("ascii", "cp1141_equiv_cp273", "cp037")

    # En dbbi (1..9): a=1,b=2,c=3,d=4,e=5,f=6,g=7,h=8,i=9 -> acdi={1,3,4,9}, ef={5,6}
    # En dbbi (0..8): a=0,b=1,c=2,d=3,e=4,f=5,g=6,h=7,i=8 -> acdi={0,2,3,8}, ef={4,5}
    valid_models_pair = []
    valid_models_stream = []

    for enc in encodings:
        codec = "cp273" if enc == "cp1141_equiv_cp273" else enc
        for cs_name, cs in charsets.items():
            try:
                raw_bytes = sorted(set(cs.encode(codec)))
            except UnicodeEncodeError:
                continue
            for K in range(5, 17):
                for digit_off in (0, 1):
                    lo_d = digit_off
                    hi_d = digit_off + 8
                    acdi_set = {0 + digit_off, 2 + digit_off, 3 + digit_off, 8 + digit_off}
                    ef_set = {4 + digit_off, 5 + digit_off}
                    # Probamos shifts de byte que mantienen q, r en [lo_d..hi_d]
                    # shift = b_min - base_min o shift in {0, 32, 48, 64, 96, 128} + shifts exactos posibles
                    candidate_shifts = set([0, 32, 48, 64, 96, 128])
                    b_min, b_max = min(raw_bytes), max(raw_bytes)
                    # Para que (b - shift)//K in [lo_d..hi_d], shift puede variar en rango estrecho
                    for target_q_min in range(lo_d, hi_d + 1):
                        candidate_shifts.add(b_min - target_q_min * K)
                    for shift in sorted(candidate_shifts):
                        for order in ("qr", "rq"):
                            pairs = []
                            fits = True
                            for b in raw_bytes:
                                val = b - shift
                                if val < 0:
                                    fits = False
                                    break
                                q, r = divmod(val, K)
                                d1, d2 = (q + digit_off, r + digit_off) if order == "qr" else (r + digit_off, q + digit_off)
                                if not (lo_d <= d1 <= hi_d and lo_d <= d2 <= hi_d):
                                    fits = False
                                    break
                                pairs.append((d1, d2))
                            if not fits or not pairs:
                                continue
                            # 1) Exclusion dentro del par (d1 in acdi => d2 not in ef)
                            intra_viol = sum(1 for d1, d2 in pairs if d1 in acdi_set and d2 in ef_set)
                            # 2) Exclusion en flujo arbitrario (cualquier par seguido de cualquier par)
                            d1_set = {d1 for d1, _ in pairs}
                            d2_set = {d2 for _, d2 in pairs}
                            inter_viol = 1 if (d2_set & acdi_set) and (d1_set & ef_set) else 0
                            # Verificar si los simbolos generados usan {ef} y {acdi} de forma no vacia
                            all_syms = d1_set | d2_set
                            has_ef = bool(all_syms & ef_set)
                            has_acdi = bool(all_syms & acdi_set)
                            if intra_viol == 0 and has_ef and has_acdi:
                                valid_models_pair.append(
                                    (enc, cs_name, K, digit_off, shift, order, len(raw_bytes), intra_viol, inter_viol, sorted(d1_set), sorted(d2_set))
                                )
                            if intra_viol == 0 and inter_viol == 0 and has_ef and has_acdi:
                                valid_models_stream.append(
                                    (enc, cs_name, K, digit_off, shift, order, len(raw_bytes), sorted(d1_set), sorted(d2_set))
                                )

    print(f"  Modelos (divmod exacto en a..i) con 0 violaciones intra-par (y con presencia de {{e,f}} y {{a,c,d,i}}): {len(valid_models_pair)}")
    print(f"  Modelos con 0 violaciones tanto intra-par COMO entre-pares (flujo completo): {len(valid_models_stream)}")
    for m in valid_models_stream[:15]:
        print("    [FLUJO-0-VIOL]", m)
    if not valid_models_stream and valid_models_pair:
        print("  Ejemplos con 0 violaciones intra-par (pero >0 entre pares):")
        for m in valid_models_pair[:12]:
            print("    [INTRA-0]", m)
    return len(valid_models_pair), len(valid_models_stream), valid_models_stream, valid_models_pair


def test_mixed_radix_and_grammar(dbbi):
    print("\n" + "=" * 78)
    print("TAREA 4C: MODELO GRAMATICAL DE LONGITUD VARIABLE Y CODIGOS DE PREFIJO/SUFIJO")
    print("=" * 78)
    # Analizamos la particion exacta cuando {a,c,d,i} son terminales / no-precedentes de {e,f}
    # vs tokens de sufijo {e,f}
    ef = set("ef")
    acdi = set("acdi")
    # En dbbi: cuales son todos los bloques terminados en {e,f} o separados por {a,c,d,i}?
    # Si {e,f} siempre es emitido como sufijo (2o char de un par con prefijo en {b,e,f,g,h}),
    # veamos cuantos tokens quedan si parseamos greedy de izquierda a derecha o derecha a izquierda:
    # Caso A: cada vez que aparece {e,f}, se une al caracter anterior (sufijo).
    # Ojo: si hay 'ee', 'ef', 'ff', en 'beee', indice 0='b', 1='e', 2='e', 3='e':
    # derecha-a-izquierda con sufijos {e,f}: 'ee' + 'be' (de derecha a izquierda)!
    toks_suf = []
    i = len(dbbi) - 1
    while i >= 0:
        if dbbi[i] in ef and i - 1 >= 0:
            toks_suf.append(dbbi[i-1:i+1])
            i -= 2
        else:
            toks_suf.append(dbbi[i])
            i -= 1
    toks_suf.reverse()
    print(f"  Parseo sufijo {{e,f}} (der->izq): {len(toks_suf)} tokens, unicos={len(set(toks_suf))}")
    print(f"    Tokens unicos ({len(set(toks_suf))}): {sorted(set(toks_suf))}")

    # Caso B: ¿Que pasa si {b, g} (n=35) son prefijos de longitud 2 y el resto longitud 1?
    # Nota: en dbbi, el ultimo char es 'e' (no b ni g), cuantos pares y singles?
    toks_bg = []
    i = 0
    while i < len(dbbi):
        if dbbi[i] in ("b", "g") and i + 1 < len(dbbi):
            toks_bg.append(dbbi[i:i+2])
            i += 2
        else:
            toks_bg.append(dbbi[i])
            i += 1
    print(f"  Parseo prefijo {{b,g}} (izq->der): {len(toks_bg)} tokens, unicos={len(set(toks_bg))}")
    print(f"    Tokens unicos ({len(set(toks_bg))}): {sorted(set(toks_bg))}")

    # Caso C: Straddling checkerboard / base mixta sobre el alfabeto {a..i}
    # En un tablero straddling de 9 digitos {1..9} con 2 filas de escape (p.ej. {b,e} o {b,g} o {e,f}):
    # Cuantos codigos unicos caben?
    # Con 7 digitos simples (1-char) + 2 escapes x 9 = 7 + 18 = 25 simbolos (para 26 letras falta 1).
    # Con 6 digitos simples + 3 escapes x 9 = 6 + 27 = 33 simbolos!
    # Con 5 digitos simples + 4 escapes x 9 = 5 + 36 = 41 simbolos!
    # Con prefijo {b,g,h,e,f} -> NO: en {e,f} como sufijo, los 7 simbolos {a,c,d,g,h,i,b} mas pares!
    # Comprobemos que letras NUNCA van seguidas de {e,f} vs cuales NUNCA van precedidas de {a,c,d,i}:
    # Si un codificador mapea 26 letras + espacio + digitos usando:
    # - 1 simbolo para {a,c,d,i} (4 codigos) + ... no alcanza 26.
    # - Pares (p, s) donde p in {b,e,f,g,h} (5) y s in {a..i} (9): 5*9 = 45 codigos + 4 simples {a,c,d,i} = 49 codigos!
    # - Si {a,c,d,i} nunca preceden a {e,f}, en un parseo donde {a,c,d,i} son los 4 terminales o 4 digitos simples,
    #   ningun par empieza por {a,c,d,i} Y {e,f} nunca son codigos simples de 1 letra!
    print("  Nota algebraica: si {e,f} nunca son tokens de 1 char (solo 2o char de pares con prefijo in {b,e,f,g,h})")
    print("  y {a,c,d,i} nunca son prefijos, entonces P({a,c,d,i} -> {e,f}) = 0 IDENTICAMENTE.")


def main():
    dbbi, faed = load_data()
    task2_matrixsumlist_alignment(dbbi)
    inspect_dbbi_transitions(dbbi)
    test_divmod_models()
    test_mixed_radix_and_grammar(dbbi)
    task3_oracle_matrixsumlist(dbbi, faed)


if __name__ == "__main__":
    main()
