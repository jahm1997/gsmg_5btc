"""
EXP 590C: El Operador Infix `dbbi (91) [matrixsumlist] faed (570)` en Dimensiones Compartidas 10, 64 y 19
          + Ensamblaje Completo de la Receta de Sopa (`shabef` = sha256, `shabefanstoo` = sha256 ans too).

  [0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance):
      - ct_phase2 (648), ct_phase3 (4090), ct_phase32 (447) + decodificadores nativos + Genesis MSL (31d)
      - Falsabilidad de regla `shabef`, sensibilidad 1-char, y calibracion Monte Carlo (200 shuffles)
  [1] PARTE A: Matriz Apilada M_{64x10} (clean70 [7x10] + faed [57x10] = 640) y Factorizaciones
               (64x10, 32x20, 16x40, 80x8) en apilados cf/fc, row/col/block-col major, mapeos 1..9, 0..8, primes, mod2
               + acoplamientos de 10 columnas C70 <-> F57
  [2] PARTE B: Acoplamiento Dimension 19 (diag_19, anti_19, D13x7 diag/anti y 19 tokens unicos tok19
               contra FAED_19x30 y FAED_30x19: productos matriciales @ y sumas de fila/col +/-/^)
  [3] PARTE C: Ensamblaje Completo de la Receta de Sopa + Oraculo Criptografico (`gsmg_oracle.py`) + SECP256K1.
"""

from __future__ import annotations

import base64
import hashlib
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
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import (  # noqa: E402
    GENESIS_14X14,
    extract_clean70,
)
from test_exp583_deterministic_dbbi_matrixsumlist_agda_genesis import (  # noqa: E402
    PRIME_SET,
    tokenize_dbbi,
)
from test_exp588a_s661_continuous_dbbi_faed_without_abba1 import (  # noqa: E402
    TeeLogger,
    ascii_metrics,
    bits_to_bytes,
    check_secp_windows,
    decode_abba,
    decode_bigint_decimal,
    load_ct,
    load_quadgrams,
    score_qg,
)
from test_exp588b_shabef_shabefanstoo_command_chain import (  # noqa: E402
    PHASE2_ANS,
    PHASE31_ANS,
    PHASE32_ANS,
    TRANS_19,
    load_soup,
    sha_hex,
    sha_raw,
)

D2L = str.maketrans("0123456789", "oabcdefghi")
L2D = str.maketrans("oabcdefghi", "0123456789")
MAPPINGS = ("1..9", "0..8", "primes", "mod2")
TAIL_PARTS = [
    "lastwordsbeforearchichoice",
    "thispassword",
    "ourfirsthintisyourlastcommand",
    "enter",
]
TAIL_RAW = "".join(TAIL_PARTS).encode("ascii")
TAIL_NOENTER = "".join(TAIL_PARTS[:-1]).encode("ascii")
TAIL_LF = "\n".join(TAIL_PARTS).encode("ascii")
TAIL_SHA_HEX = "".join(sha_hex(p) for p in TAIL_PARTS).encode("ascii")
TAIL_SHA_HEX_NOENTER = "".join(sha_hex(p) for p in TAIL_PARTS[:-1]).encode("ascii")
TAIL_SHA_RAW = b"".join(sha_raw(p) for p in TAIL_PARTS)


def map_vec(s: str, mode: str) -> np.ndarray:
    """Convierte cadena a..i a vector entero segun mapeo determinista."""
    if mode == "1..9":
        return np.array([ord(c) - 96 for c in s], dtype=np.int64)
    if mode == "0..8":
        return np.array([ord(c) - 97 for c in s], dtype=np.int64)
    if mode == "primes":
        return np.array([1 if c in PRIME_SET else 0 for c in s], dtype=np.int64)
    if mode == "mod2":
        return np.array([(ord(c) - 96) % 2 for c in s], dtype=np.int64)
    raise ValueError(f"Mapeo desconocido: {mode}")


def mean_std_max(xs: list[float]) -> tuple[float, float, float]:
    """Calcula (media, desviacion estandar poblacional, maximo)."""
    mu = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - mu) ** 2 for x in xs) / len(xs))
    return mu, sd, max(xs)


def register_msl_item(
    val: bytes | str,
    label: str,
    is_core: bool,
    msl_items: dict[bytes, tuple[str, bool]],
    secp_hits: list[tuple[str, int, str]],
) -> None:
    """Registra una salida `matrixsumlist` y verifica SECP256K1 si tiene >= 32 bytes."""
    b = val.encode("utf-8") if isinstance(val, str) else val
    if not b:
        return
    if len(b) >= 32:
        check_secp_windows(b, label, secp_hits)
    prev = msl_items.get(b)
    if prev is None:
        msl_items[b] = (label, is_core)
    elif is_core and not prev[1]:
        msl_items[b] = (prev[0], True)


def extract_array_representations(
    arr: np.ndarray | list[int],
    label: str,
    is_core: bool,
    qg: dict[str, float],
    floor: float,
    msl_items: dict[bytes, tuple[str, bool]],
    secp_hits: list[tuple[str, int, str]],
    qg_records: list[tuple[float, str, str]],
    byte_records: list[tuple[float, int, float, str, bytes]],
) -> None:
    """Extrae hex(%16), raw bytes, ASCII directo, mod26, mod10, mod2 y decimal BigInt de un vector entero."""
    vals = [int(x) for x in arr]
    n = len(vals)

    # 1. Hex (%16) -> 64 chars para rsum_64; si longitud par, 32 raw bytes
    hex_s = "".join(f"{v % 16:x}" for v in vals)
    register_msl_item(hex_s, f"{label}:hex16", is_core, msl_items, secp_hits)
    if len(hex_s) % 2 == 0:
        hb = bytes.fromhex(hex_s)
        register_msl_item(hb, f"{label}:hex16_bytes", is_core, msl_items, secp_hits)
        r_hb, _, _, run_hb = ascii_metrics(hb)
        ent_hb = gsmg_oracle.entropia_shannon(hb) if len(hb) >= 16 else 8.0
        byte_records.append((r_hb, run_hb, ent_hb, f"{label}:hex16_bytes", hb))

    # 2. Direct bytes (%256) -> 64B ASCII/bin para 64x10, 32B para 32x20
    db = bytes(v % 256 for v in vals)
    register_msl_item(db, f"{label}:dirB", is_core, msl_items, secp_hits)
    r_db, _, _, run_db = ascii_metrics(db)
    ent_db = gsmg_oracle.entropia_shannon(db) if len(db) >= 16 else 8.0
    byte_records.append((r_db, run_db, ent_db, f"{label}:dirB", db))

    # 3. Mod 26 (0-based y 1-based) -> Quadgrams
    az0 = "".join(chr(97 + (v % 26)) for v in vals)
    az1 = "".join(chr(97 + ((v - 1) % 26)) for v in vals)
    register_msl_item(az0, f"{label}:az0", is_core, msl_items, secp_hits)
    register_msl_item(az1, f"{label}:az1", False, msl_items, secp_hits)
    if n >= 16:
        qg_records.append((score_qg(az0, qg, floor), f"{label}:az0", az0))
        qg_records.append((score_qg(az1, qg, floor), f"{label}:az1", az1))

    # 4. Mod 10 (digitos -> cadena, D2L, BigInt->bytes)
    d10 = "".join(str(v % 10) for v in vals)
    register_msl_item(d10, f"{label}:d10", is_core, msl_items, secp_hits)
    register_msl_item(d10.translate(D2L), f"{label}:d10_d2l", False, msl_items, secp_hits)
    b_d10 = decode_bigint_decimal(d10)
    if b_d10:
        register_msl_item(b_d10, f"{label}:d10_big", is_core and len(b_d10) >= 8, msl_items, secp_hits)
        r_d10, _, _, run_d10 = ascii_metrics(b_d10)
        if r_d10 >= 0.70 or run_d10 >= 6 or len(b_d10) == 32:
            byte_records.append((r_d10, run_d10, gsmg_oracle.entropia_shannon(b_d10), f"{label}:d10_big", b_d10))

    # 5. Mod 2 (bits -> bitstring y bytes empaquetados MSB/LSB)
    bits = [v % 2 for v in vals]
    bstr = "".join(str(b) for b in bits)
    register_msl_item(bstr, f"{label}:bits", False, msl_items, secp_hits)
    if n >= 8:
        for ord_lbl, msb in (("msb", True), ("lsb", False)):
            bp = bits_to_bytes(bits, msb_first=msb)
            register_msl_item(bp, f"{label}:bits_{ord_lbl}", is_core and msb, msl_items, secp_hits)

    # 6. Concatenacion decimal (`matrixsumlist` literal) + BigInt -> bytes
    dec_cat = "".join(str(abs(v)) for v in vals)
    register_msl_item(dec_cat, f"{label}:dec", is_core, msl_items, secp_hits)
    b_dec = decode_bigint_decimal(dec_cat)
    if b_dec:
        register_msl_item(b_dec, f"{label}:dec_big", is_core, msl_items, secp_hits)
        r_dec, _, _, run_dec = ascii_metrics(b_dec)
        ent_dec = gsmg_oracle.entropia_shannon(b_dec) if len(b_dec) >= 16 else 8.0
        byte_records.append((r_dec, run_dec, ent_dec, f"{label}:dec_big", b_dec))

    # 7. Plegamientos pares -> 32 bytes crudos cuando len == 64
    if n == 64:
        folds = [
            ("pair_add", bytes((vals[2 * i] + vals[2 * i + 1]) % 256 for i in range(32))),
            ("pair_xor", bytes((vals[2 * i] ^ vals[2 * i + 1]) % 256 for i in range(32))),
            ("pair_dec", bytes((vals[2 * i] * 10 + vals[2 * i + 1]) % 256 for i in range(32))),
            ("half_add", bytes((vals[i] + vals[i + 32]) % 256 for i in range(32))),
            ("half_xor", bytes((vals[i] ^ vals[i + 32]) % 256 for i in range(32))),
            ("half_sub", bytes((vals[i] - vals[i + 32]) % 256 for i in range(32))),
        ]
        for fname, fb in folds:
            register_msl_item(fb, f"{label}:{fname}", is_core, msl_items, secp_hits)
            r_f, _, _, run_f = ascii_metrics(fb)
            byte_records.append((r_f, run_f, gsmg_oracle.entropia_shannon(fb), f"{label}:{fname}", fb))


def section0_controls(
    soup: dict[str, str],
    clean70_c4610: str,
    qg: dict[str, float],
    floor: float,
) -> dict[str, tuple[float, float, float]]:
    """[0] Controles positivos reales y ablaciones contrafactuales (/strict-compliance)."""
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
    assert res_p2 is not None and res_p2.get("racha") == 648
    assert res_p3 is not None and res_p3.get("racha") == 4090
    assert res_p32 is not None and res_p32.get("racha") == 447
    print(
        f"  [CTRL 1 PASS] ct_phase2={res_p2['racha']} | ct_phase3={res_p3['racha']} | "
        f"ct_phase32={res_p32['racha']}"
    )

    dbbi, faed = soup["dbbi"], soup["faed"]
    assert len(dbbi) == 91 and len(faed) == 570 and len(clean70_c4610) == 70
    assert len(clean70_c4610) + len(faed) == 640 == 64 * 10 == 32 * 20 == 16 * 40 == 80 * 8
    assert decode_abba(soup["abba1"]) == b"matrixsumlist" and decode_abba(soup["abba2"]) == b"enter"
    assert decode_bigint_decimal(soup["AGDA"].translate(TRANS_19)) == b"lastwordsbeforearchichoice"
    assert decode_bigint_decimal(soup["CFOB"].translate(TRANS_19)) == b"thispassword"
    assert soup["p3_tag"] == "shabef" and "sha" + soup["p3_tag"][3:].translate(L2D) == "sha256"
    assert soup["p3_hint"] == "ourfirsthintisyourlastcommand" and soup["p4_tag"] == "shabefanstoo"
    assert base64.b64decode(soup["H1_63"] + "z" + soup["H2_64"]) == load_ct("ct_salphaseion.txt")

    G14 = np.array(GENESIS_14X14, dtype=np.int64)
    msl_gen = "".join(str(int(x)) for x in G14.sum(axis=1).tolist() + G14.sum(axis=0).tolist())
    assert msl_gen == "6108766549978798108108736759668"
    tok63 = tokenize_dbbi(dbbi)
    assert len(tok63) == 63 and len(set(tok63)) == 19
    print(
        f"  [CTRL 2 PASS] Sopa 1075B + H1+H2==ct_salphaseion | Genesis_MSL=31d ok | "
        f"clean70(70)+faed(570)=640 (64x10) | dbbi tok63=63 (19 unicos), 19 diags <-> faed 19x30"
    )

    # Ablacion 1: falsabilidad `shabef` + sensibilidad 1-char en 64x10 y 19x30
    ct_p2 = load_ct("ct_phase2.txt")
    for pw_bad, md_bad in [
        (PHASE2_ANS.encode("ascii"), "sha256"),
        (sha_hex(PHASE2_ANS).upper().encode("ascii"), "sha256"),
        (sha_raw(PHASE2_ANS), "sha256"),
        (sha_hex(PHASE2_ANS).encode("ascii"), "md5"),
    ]:
        assert gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_bad, md=md_bad) is None

    s640_orig = map_vec(clean70_c4610 + faed, "1..9")
    s640_mut = s640_orig.copy()
    s640_mut[0] = (s640_mut[0] % 9) + 1
    hx_o = "".join(f"{x % 16:x}" for x in s640_orig.reshape(64, 10).sum(axis=1))
    hx_m = "".join(f"{x % 16:x}" for x in s640_mut.reshape(64, 10).sum(axis=1))
    assert hx_o != hx_m

    # Ablacion 2: calibracion nula Monte Carlo (200 shuffles)
    rng = random.Random(590)
    d_list, f_list, s_list = list(dbbi), list(faed), list(clean70_c4610 + faed)
    mc_64_qg, mc_64_ent, mc_32_qg, mc_19p_qg, mc_19d_qg = [], [], [], [], []
    for _ in range(200):
        rng.shuffle(s_list)
        v640 = map_vec("".join(s_list), "1..9")
        r64 = v640.reshape(64, 10).sum(axis=1)
        r32 = v640.reshape(32, 20).sum(axis=1)
        mc_64_qg.append(score_qg("".join(chr(97 + int(x) % 26) for x in r64), qg, floor))
        mc_64_ent.append(gsmg_oracle.entropia_shannon(bytes(int(x) % 256 for x in r64)))
        mc_32_qg.append(score_qg("".join(chr(97 + int(x) % 26) for x in r32), qg, floor))

        rng.shuffle(d_list)
        rng.shuffle(f_list)
        D = map_vec("".join(d_list), "1..9").reshape(7, 13)
        d19 = np.array([int(np.trace(D, offset=k)) for k in range(-6, 13)], dtype=np.int64)
        F = map_vec("".join(f_list), "1..9").reshape(19, 30)
        prod30 = d19 @ F
        diff19 = F.sum(axis=1) - d19
        mc_19p_qg.append(score_qg("".join(chr(97 + int(x) % 26) for x in prod30), qg, floor))
        mc_19d_qg.append(score_qg("".join(chr(97 + int(x) % 26) for x in diff19), qg, floor))

    stats = {
        "mc64_qg": mean_std_max(mc_64_qg),
        "mc64_ent": mean_std_max(mc_64_ent),
        "mc32_qg": mean_std_max(mc_32_qg),
        "mc19p_qg": mean_std_max(mc_19p_qg),
        "mc19d_qg": mean_std_max(mc_19d_qg),
    }
    print(
        f"  [ABL 1 PASS] shabef falsable (4/4) & sensibilidad 1-char ok | MC 200x: "
        f"64_QG={stats['mc64_qg'][0]:.3f}(max={stats['mc64_qg'][2]:.3f}), "
        f"64_ent={stats['mc64_ent'][0]:.3f}, 32_QG={stats['mc32_qg'][0]:.3f}(max={stats['mc32_qg'][2]:.3f}), "
        f"19p_QG={stats['mc19p_qg'][0]:.3f}(max={stats['mc19p_qg'][2]:.3f}), "
        f"19d_QG={stats['mc19d_qg'][0]:.3f}(max={stats['mc19d_qg'][2]:.3f})"
    )
    return stats


def section1_part_a_640_stacked(
    soup: dict[str, str],
    clean70_c4610: str,
    clean70_canon: str,
    mc_stats: dict[str, tuple[float, float, float]],
    qg: dict[str, float],
    floor: float,
    msl_items: dict[bytes, tuple[str, bool]],
    secp_hits: list[tuple[str, int, str]],
) -> None:
    """[1] PARTE A: Matriz apilada M_{64x10} (clean70+faed=640) y factorizaciones 32x20, 16x40, 80x8."""
    print("\n" + "=" * 94)
    print("=== [1] PARTE A: MATRIZ APILADA M_64x10 (clean70 [7x10] + faed [57x10] = 640) & SUBFORMAS ===")
    print("=" * 94)

    faed = soup["faed"]
    salph_ct80 = load_ct("ct_salphaseion.txt")[16:]
    p32t_ct80 = load_ct("ct_p32_trailing.txt")[16:]
    qg_records: list[tuple[float, str, str]] = []
    byte_records: list[tuple[float, int, float, str, bytes]] = []
    xor80_records: list[tuple[float, int, float, str, bytes]] = []

    # Impresion diagnostica canonica de M64x10 (clean70_c4610 + faed, 1..9 y 0..8)
    for mname in ("1..9", "0..8"):
        v_cf = map_vec(clean70_c4610 + faed, mname)
        M64 = v_cf.reshape(64, 10)
        rs64 = M64.sum(axis=1).tolist()
        cs10 = M64.sum(axis=0).tolist()
        hx64 = "".join(f"{x % 16:x}" for x in rs64)
        az64 = "".join(chr(97 + (x % 26)) for x in rs64)
        d10_64 = "".join(str(x % 10) for x in rs64)
        b_dir = bytes(x % 256 for x in rs64)
        rs32 = v_cf.reshape(32, 20).sum(axis=1).tolist()
        print(f"  [M64x10 c4610+faed ({mname})]")
        print(f"    rsum_64[:16]={rs64[:16]} ... csum_10={cs10} (tot={sum(cs10)})")
        print(f"    hex64(rsum%16) = {hx64}")
        print(f"    az64(rsum%26)  = {az64}")
        print(f"    d10(rsum%10)   = {d10_64}")
        print(f"    dir64_bytes    = {b_dir!r}")
        print(f"    M32x20 rsum_32 = {bytes(x % 256 for x in rs32)!r}")

    # Recorrido exhaustivo de configuraciones deterministas
    clean_variants = [("c4610", clean70_c4610), ("canon", clean70_canon)]
    shapes = [(64, 10), (32, 20), (16, 40), (80, 8)]

    for cname, c70 in clean_variants:
        for mname in MAPPINGS:
            vc = map_vec(c70, mname)
            vf = map_vec(faed, mname)

            # Acoplamientos de 10 columnas entre C70 (7x10) y F57 (57x10)
            for ord_10 in ("C", "F"):
                c10 = vc.reshape((7, 10), order=ord_10).sum(axis=0)
                f10 = vf.reshape((57, 10), order=ord_10).sum(axis=0)
                for lbl10, arr10 in [
                    (f"{cname}:10col({ord_10}):{mname}:f-c", f10 - c10),
                    (f"{cname}:10col({ord_10}):{mname}:c-f", c10 - f10),
                    (f"{cname}:10col({ord_10}):{mname}:f^c", f10 ^ c10),
                ]:
                    extract_array_representations(
                        arr10, lbl10, cname == "c4610", qg, floor, msl_items, secp_hits, qg_records, byte_records
                    )

            # Producto matricial F57x10 @ C7x10.T (57x7) para c4610
            if cname == "c4610":
                P57x7 = vf.reshape(57, 10) @ vc.reshape(7, 10).T
                for ax_lbl, arr_p in [("rsum57", P57x7.sum(axis=1)), ("csum7", P57x7.sum(axis=0))]:
                    extract_array_representations(
                        arr_p, f"c4610:F@C.T:{mname}:{ax_lbl}", False, qg, floor, msl_items, secp_hits, qg_records, byte_records
                    )

            # Matrices 640: apilado cf/fc x orden C/F (+ blkF para 64x10) x 4 formas
            for sname, v640 in [("cf", np.concatenate([vc, vf])), ("fc", np.concatenate([vf, vc]))]:
                for R, C in shapes:
                    mat_list: list[tuple[str, np.ndarray]] = [
                        ("C", v640.reshape((R, C), order="C")),
                        ("F", v640.reshape((R, C), order="F")),
                    ]
                    if (R, C) == (64, 10):
                        c_blk = vc.reshape((7, 10), order="F")
                        f_blk = vf.reshape((57, 10), order="F")
                        blk = np.vstack([c_blk, f_blk] if sname == "cf" else [f_blk, c_blk])
                        mat_list.append(("blkF", blk))

                    for ord_lbl, mat in mat_list:
                        rsum = mat.sum(axis=1)
                        csum = mat.sum(axis=0)
                        rc_cat = np.concatenate([rsum, csum])
                        cr_cat = np.concatenate([csum, rsum])
                        core_flag = cname == "c4610" and ord_lbl in ("C", "F")
                        base_lbl = f"{cname}:{sname}:{R}x{C}:{ord_lbl}:{mname}"

                        extract_array_representations(
                            rsum, f"{base_lbl}:rsum", core_flag, qg, floor, msl_items, secp_hits, qg_records, byte_records
                        )
                        extract_array_representations(
                            csum, f"{base_lbl}:csum", core_flag and R == 64, qg, floor, msl_items, secp_hits, qg_records, byte_records
                        )
                        # matrixsumlist literal: rsum + csum (concat decimal y su BigInt)
                        dec_rc = "".join(str(int(x)) for x in rc_cat)
                        dec_cr = "".join(str(int(x)) for x in cr_cat)
                        register_msl_item(dec_rc, f"{base_lbl}:r+c_dec", core_flag, msl_items, secp_hits)
                        register_msl_item(dec_cr, f"{base_lbl}:c+r_dec", False, msl_items, secp_hits)
                        b_rc = decode_bigint_decimal(dec_rc)
                        if b_rc:
                            register_msl_item(b_rc, f"{base_lbl}:r+c_big", core_flag, msl_items, secp_hits)

                        # Empaquetado binario 640 bits -> 80 bytes para mod2/primes en 64x10 y 80x8
                        if mname in ("mod2", "primes") and (R, C) in ((64, 10), (80, 8)) and ord_lbl in ("C", "F"):
                            for seq_lbl, seq in (("row", mat.ravel().tolist()), ("col", mat.T.ravel().tolist())):
                                for inv_lbl, bseq in (("pos", seq), ("inv", [1 - int(x) for x in seq])):
                                    b80 = bits_to_bytes(bseq, msb_first=True)
                                    t80 = f"{base_lbl}:{seq_lbl}:{inv_lbl}"
                                    register_msl_item(b80, t80, False, msl_items, secp_hits)
                                    for ct_lbl, ct80 in (("salph80", salph_ct80), ("p32t80", p32t_ct80)):
                                        xb = bytes(a ^ b for a, b in zip(b80, ct80))
                                        check_secp_windows(xb, f"{t80}^{ct_lbl}", secp_hits)
                                        rx, _, _, runx = ascii_metrics(xb)
                                        ex = gsmg_oracle.entropia_shannon(xb)
                                        xor80_records.append((rx, runx, ex, f"{t80}^{ct_lbl}", xb))

    qg_records.sort(key=lambda t: t[0], reverse=True)
    byte_records.sort(key=lambda t: (t[0], t[1], -t[2]), reverse=True)
    low_ent = sorted([b for b in byte_records if len(b[4]) >= 32], key=lambda t: t[2])
    xor80_records.sort(key=lambda t: (t[0], t[1]), reverse=True)

    mu64, sd64, mx64 = mc_stats["mc64_qg"]
    mu32, sd32, mx32 = mc_stats["mc32_qg"]
    mu_ent, sd_ent, _ = mc_stats["mc64_ent"]
    print(f"\n  [Resumen Parte A] Salidas unicas msl_items={len(msl_items)}")
    print(f"  Top 6 Quadgrams (mod26) [MC64 mean={mu64:.3f} max={mx64:.3f} | MC32 mean={mu32:.3f} max={mx32:.3f}]:")
    for qv, lbl, txt in qg_records[:6]:
        ref_mu, ref_sd = (mu64, sd64) if len(txt) >= 64 else (mu32, sd32)
        print(f"    QG={qv:7.3f} (z={(qv-ref_mu)/max(1e-9,ref_sd):+5.2f}) len={len(txt):2d} [{lbl:38s}] -> {txt[:48]!r}")
    print(f"  Top 5 Menor Entropia Shannon (>=32B, MC64_ent={mu_ent:.3f}+/-{sd_ent:.3f}):")
    for r, run, ent, lbl, bs in low_ent[:5]:
        print(f"    ent={ent:.3f} ascii={r*100:5.1f}% run={run:2d} len={len(bs):2d} [{lbl:38s}] -> {bs[:36]!r}")
    if xor80_records:
        r0, run0, ent0, lbl0, bs0 = xor80_records[0]
        print(f"  Top XOR 80B vs CT: {r0*100:5.1f}% run={run0:2d} ent={ent0:.3f} [{lbl0}] -> {bs0[:32]!r}")


def build_tok19_vectors(dbbi: str) -> list[tuple[str, np.ndarray]]:
    """Construye vectores deterministas de longitud 19 a partir de los 19 tokens unicos de dbbi."""
    tok63 = tokenize_dbbi(dbbi)
    cnt = Counter(tok63)
    first_19 = list(dict.fromkeys(tok63))
    sorted_19 = sorted(cnt)
    desc_19 = [t for t, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))]
    assert len(first_19) == 19

    def tok_sum19(t: str) -> int:
        return sum(ord(c) - 96 for c in t)

    def tok_b9(t: str) -> int:
        return (ord(t[0]) - 96) if len(t) == 1 else 9 * (ord(t[0]) - 96) + (ord(t[1]) - 96)

    return [
        ("tok19_freq_first", np.array([cnt[t] for t in first_19], dtype=np.int64)),
        ("tok19_freq_sorted", np.array([cnt[t] for t in sorted_19], dtype=np.int64)),
        ("tok19_freq_desc", np.array([cnt[t] for t in desc_19], dtype=np.int64)),
        ("tok19_sum19_first", np.array([tok_sum19(t) for t in first_19], dtype=np.int64)),
        ("tok19_sum19_sorted", np.array([tok_sum19(t) for t in sorted_19], dtype=np.int64)),
        ("tok19_b9_first", np.array([tok_b9(t) for t in first_19], dtype=np.int64)),
        ("tok19_b9_sorted", np.array([tok_b9(t) for t in sorted_19], dtype=np.int64)),
    ]


def section2_part_b_dim19_coupling(
    soup: dict[str, str],
    mc_stats: dict[str, tuple[float, float, float]],
    qg: dict[str, float],
    floor: float,
    msl_items: dict[bytes, tuple[str, bool]],
    secp_hits: list[tuple[str, int, str]],
) -> None:
    """[2] PARTE B: Acoplamiento Dimension 19 entre dbbi (19 diags/tokens) y faed (19x30 / 30x19)."""
    print("\n" + "=" * 94)
    print("=== [2] PARTE B: ACOPLAMIENTO DIMENSION 19 (dbbi 19 diags/tokens x faed 19x30 & 30x19) ===")
    print("=" * 94)

    dbbi, faed = soup["dbbi"], soup["faed"]
    qg_records: list[tuple[float, str, str]] = []
    byte_records: list[tuple[float, int, float, str, bytes]] = []

    # Vectores de longitud 19 de dbbi
    vecs_19_by_map: dict[str, list[tuple[str, np.ndarray]]] = {}
    for mname in MAPPINGS:
        dv = map_vec(dbbi, mname)
        D7x13 = dv.reshape(7, 13)
        D13x7 = dv.reshape(13, 7)
        d_list = [
            ("diag7x13", np.array([int(np.trace(D7x13, offset=k)) for k in range(-6, 13)], dtype=np.int64)),
            ("anti7x13", np.array([int(np.trace(np.fliplr(D7x13), offset=k)) for k in range(-6, 13)], dtype=np.int64)),
        ]
        if mname in ("1..9", "0..8"):
            d_list += [
                ("diag13x7", np.array([int(np.trace(D13x7, offset=k)) for k in range(-12, 7)], dtype=np.int64)),
                ("anti13x7", np.array([int(np.trace(np.fliplr(D13x7), offset=k)) for k in range(-12, 7)], dtype=np.int64)),
            ]
        vecs_19_by_map[mname] = d_list

    tok19_vecs = build_tok19_vectors(dbbi)

    # Impresion canonica 1..9
    diag19_19 = vecs_19_by_map["1..9"][0][1]
    anti19_19 = vecs_19_by_map["1..9"][1][1]
    F19_19 = map_vec(faed, "1..9").reshape(19, 30)
    fr19_19 = F19_19.sum(axis=1)
    print(f"  diag_19 (7x13, 1..9)      : {diag19_19.tolist()}")
    print(f"  anti_19 (7x13, 1..9)      : {anti19_19.tolist()}")
    print(f"  FAED_19x30 rsum_19 (1..9) : {fr19_19.tolist()}")
    print(f"  rsum_19 - diag_19         : {(fr19_19 - diag19_19).tolist()}")
    print(f"  diag_19 @ FAED_19x30[:10] : {(diag19_19 @ F19_19)[:10].tolist()} (len=30)")
    print(f"  tok19_freq_first          : {tok19_vecs[0][1].tolist()}")

    # Cruces por cada mapeo de FAED (19x30 y 30x19)
    for mf in MAPPINGS:
        fv = map_vec(faed, mf)
        F19x30 = fv.reshape(19, 30)
        F30x19 = fv.reshape(30, 19)
        f_rsum19 = F19x30.sum(axis=1)
        f_csum19 = F30x19.sum(axis=0)
        f_csum30 = F19x30.sum(axis=0)

        # Seleccionar vectores 19: mismo mapeo + diag/anti 1..9 y 0..8 + tok19 cuando mf in (1..9, 0..8)
        cand_v19: list[tuple[str, np.ndarray, bool]] = []
        for md, vlist in vecs_19_by_map.items():
            for vname, v19 in vlist:
                if md == mf or md in ("1..9", "0..8"):
                    cand_v19.append((f"{md}:{vname}", v19, md == mf and "7x13" in vname))
        if mf in ("1..9", "0..8"):
            for tname, tvec in tok19_vecs:
                cand_v19.append((tname, tvec, "freq_first" in tname or "sum19_first" in tname))

        for vlbl, v19, is_core in cand_v19:
            # 1. Productos matriciales -> 30 numeros
            for p_lbl, prod30 in [
                (f"{vlbl}@F19x30({mf})", v19 @ F19x30),
                (f"F30x19({mf})@{vlbl}", F30x19 @ v19),
            ]:
                extract_array_representations(
                    prod30, p_lbl, is_core, qg, floor, msl_items, secp_hits, qg_records, byte_records
                )
            if is_core and "diag7x13" in vlbl:
                extract_array_representations(
                    v19[::-1] @ F19x30, f"{vlbl}_rev@F19x30({mf})", False, qg, floor, msl_items, secp_hits, qg_records, byte_records
                )

            # 2. Diferencias / Sumas / XOR de los 19 row/col sums de FAED contra v19
            for f19_lbl, f19_vec in (("Fr19", f_rsum19), ("Fc19", f_csum19)):
                for op_lbl, res19 in [
                    ("sub", f19_vec - v19),
                    ("rsub", v19 - f19_vec),
                    ("add", f19_vec + v19),
                    ("xor", f19_vec ^ v19),
                ]:
                    tag19 = f"{f19_lbl}({mf})_{op_lbl}_{vlbl}"
                    extract_array_representations(
                        res19, tag19, is_core and f19_lbl == "Fr19", qg, floor, msl_items, secp_hits, qg_records, byte_records
                    )
                    if is_core and f19_lbl == "Fr19" and op_lbl in ("sub", "xor"):
                        dec49 = "".join(str(abs(int(x))) for x in np.concatenate([res19, f_csum30]))
                        register_msl_item(dec49, f"{tag19}+Fc30_dec", False, msl_items, secp_hits)

    qg_records.sort(key=lambda t: t[0], reverse=True)
    byte_records.sort(key=lambda t: (t[0], t[1], -t[2]), reverse=True)
    mu_p, sd_p, mx_p = mc_stats["mc19p_qg"]
    mu_d, sd_d, mx_d = mc_stats["mc19d_qg"]

    print(f"\n  [Resumen Parte B] Total acumulado msl_items={len(msl_items)}")
    print(f"  Top 6 Quadgrams en Dim 19 [MC_prod30 max={mx_p:.3f} | MC_diff19 max={mx_d:.3f}]:")
    for qv, lbl, txt in qg_records[:6]:
        ref_mu, ref_sd = (mu_p, sd_p) if len(txt) == 30 else (mu_d, sd_d)
        print(f"    QG={qv:7.3f} (z={(qv-ref_mu)/max(1e-9,ref_sd):+5.2f}) len={len(txt):2d} [{lbl:40s}] -> {txt!r}")
    print("  Top 6 Salidas Byte/ASCII en Dim 19:")
    for r, run, ent, lbl, bs in byte_records[:6]:
        print(f"    ascii={r*100:5.1f}% run={run:2d} ent={ent:.3f} len={len(bs):2d} [{lbl:40s}] -> {bs[:42]!r}")


def section3_part_c_soup_and_oracle(
    msl_items: dict[bytes, tuple[str, bool]],
    secp_hits: list[tuple[str, int, str]],
) -> tuple[int, int, int, int, float]:
    """[3] PARTE C: Ensamblaje de sopa completa (`shabef`/`shabefanstoo`) + oraculo `gsmg_oracle.py`."""
    print("\n" + "=" * 94)
    print("=== [3] PARTE C: ENSAMBLAJE DE SOPA COMPLETA (`shabef`/`shabefanstoo`) + ORACULO AES ===")
    print("=" * 94)

    pws: set[bytes] = set()
    core_count = 0
    for m_bytes, (_lbl, is_core) in msl_items.items():
        if len(m_bytes) > 600:
            continue
        m_shx = sha_hex(m_bytes).encode("ascii")
        # 1) Valor matrixsumlist directo + sha256(val)
        pws.add(m_bytes)
        pws.add(m_shx)

        # 2) Cadena completa de la sopa cruda + sha256(cadena)
        raw_chain = m_bytes + TAIL_RAW
        pws.add(raw_chain)
        pws.add(sha_hex(raw_chain).encode("ascii"))

        # 3) Cadena con sha256 aplicado a cada parte (`shabefanstoo`) + sha256(cadena)
        sha_chain = m_shx + TAIL_SHA_HEX
        pws.add(sha_chain)
        pws.add(sha_hex(sha_chain).encode("ascii"))

        # 4) Variantes adicionales para candidatos nucleo (sin 'enter', LF, raw32, asimetricos, 479484)
        if is_core:
            core_count += 1
            for extra in (
                m_bytes + TAIL_NOENTER,
                m_shx + TAIL_SHA_HEX_NOENTER,
                b"\n".join([m_bytes] + [p.encode("ascii") for p in TAIL_PARTS]),
                b"\n".join([m_bytes] + [p.encode("ascii") for p in TAIL_PARTS[:-1]]),
                sha_raw(m_bytes) + TAIL_SHA_RAW,
                m_shx + TAIL_RAW,
                m_bytes + TAIL_SHA_HEX,
                m_bytes + b"lastwordsbeforearchichoice" + b"thispassword",
                b"479484" + m_bytes + b"ciaobellao",
                b"479484" + m_bytes + b"ciaobellao8686",
            ):
                pws.add(extra)
                pws.add(sha_hex(extra).encode("ascii"))

    pw_list = sorted(pws)
    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]
    n_evals = len(pw_list) * len(cts) * 2
    print(f"  Salidas matrixsumlist unicas: {len(msl_items)} (nucleo extendido={core_count})")
    print(f"  Passphrases unicas en oraculo: {len(pw_list)} -> {n_evals} evals AES (3 CTs x 2 KDFs)")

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
    print(f"  Oraculo finalizado en {dt:.2f}s | AES_Hits={hits} | SECP256K1_Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), n_evals, hits, len(secp_hits), dt


def main() -> None:
    out_path = BASE_DIR / "out_exp590c.txt"
    tee = TeeLogger(out_path)
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        soup = load_soup()
        dbbi = soup["dbbi"]
        clean70_c4610 = "".join(dbbi[i] for i in range(91) if (i % 13) not in (4, 6, 10))
        rows7 = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
        clean70_canon, _ = extract_clean70(
            rows7, [(4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 11), (4, 6, 11)]
        )
        qg, floor = load_quadgrams()

        mc_stats = section0_controls(soup, clean70_c4610, qg, floor)
        msl_items: dict[bytes, tuple[str, bool]] = {}
        secp_hits: list[tuple[str, int, str]] = []

        section1_part_a_640_stacked(
            soup, clean70_c4610, clean70_canon, mc_stats, qg, floor, msl_items, secp_hits
        )
        section2_part_b_dim19_coupling(
            soup, mc_stats, qg, floor, msl_items, secp_hits
        )
        n_pws, n_evals, hits, n_secp, dt_eval = section3_part_c_soup_and_oracle(msl_items, secp_hits)

        print("\n" + "=" * 94)
        print(
            f"EXP 590C FINALIZADO en {time.time() - t0:.2f}s | MSL_Items={len(msl_items)} "
            f"| Passphrases={n_pws} | Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={n_secp}"
        )
        print("=" * 94)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
