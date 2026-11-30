"""
EXP 583: Evaluacion Determinista Sin Sobreajuste de dbbi (7x13=91) contra:
  [0] Controles Positivos y Ablacion Contrafactual (/strict-compliance).
  [1] FRENTE 1: Operador literal matrixsumlist (abba1, 8x13=104) sobre dbbi (7x13=91).
  [2] FRENTE 2: Espejo exacto 63 tokens (dbbi) <-> 63 digitos (agda) y lastwords (26B).
  [3] FRENTE 3: Tablero Genesis 14x14 (det=-86, tr=7), Espiral 91 ceros, triu/tril 91, M91.
  [4] Oraculo Criptografico AES-256-CBC (gsmg_oracle.py) y SECP256K1.
"""

from __future__ import annotations

import base64
import hashlib
import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle
from test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5 import GENESIS_14X14

M91 = (
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALF"
    "ANDTHEYALSONEEDFUNDSTOLIVE"
).lower()
LASTWORDS = "lastwordsbeforearchichoice"
MSL_STR = "matrixsumlist"
COSMIC_PREFIX = "479484matrixsumlistciaobellao"
TRANS_DEC = str.maketrans("abcdefghio", "1234567890")
PRIME_SET = frozenset("bceg")


def load_ct(name: str) -> bytes:
    """Carga un texto cifrado OpenSSL (crudo o base64)."""
    raw = (BASE_DIR / name).read_bytes().strip()
    return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def load_soup() -> dict[str, str]:
    """Extrae los segmentos canonicos desde sopa_salphaseion_cruda.txt."""
    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, agda, cfob, p3, p4 = raw.split("z")
    return {
        "dbbi": p0[:91], "abba1": p0[91:195], "faed": p0[195:],
        "agda": agda, "cfob": cfob, "p3": p3, "abba2": p4[:40],
    }


def decode_bigint_ascii(dec_str: str) -> bytes:
    """Decodificador nativo del autor: cadena decimal -> BigInt -> Hex -> bytes."""
    clean = dec_str.lstrip("0")
    if not clean:
        return b"\x00"
    hx = hex(int(clean, 10))[2:]
    return bytes.fromhex(("0" + hx) if len(hx) % 2 else hx)


def decode_abba_bytes(abba: str) -> bytes:
    """Decodifica flujo binario 'a'=0, 'b'=1 en bloques de 8 bits big-endian."""
    bits = abba.replace("a", "0").replace("b", "1")
    return bytes(int(bits[i : i + 8], 2) for i in range(0, len(bits), 8))


def ascii_stats(bs: bytes) -> tuple[int, int, int, int]:
    """Retorna (imprimibles, minusculas_az, len_total, max_racha_imprimible)."""
    if not bs:
        return 0, 0, 0, 0
    return (
        sum(32 <= b <= 126 for b in bs),
        sum(97 <= b <= 122 for b in bs),
        len(bs),
        gsmg_oracle.racha_imprimible(bs),
    )


def tokenize_dbbi(dbbi: str) -> list[str]:
    """Tokenizacion VIC de dbbi (91 chars) con escapes 'b' y 'e' -> 63 tokens."""
    tokens: list[str] = []
    i = 0
    while i < len(dbbi):
        if dbbi[i] in ("b", "e") and i + 1 < len(dbbi):
            tokens.append(dbbi[i : i + 2])
            i += 2
        else:
            tokens.append(dbbi[i])
            i += 1
    return tokens


def add_bytes_and_str(
    bs: bytes, label: str, str_cands: set[str], byte_cands: set[bytes],
    notable: list[tuple[float, int, str, bytes]], primary_cands: set[str] | None = None,
    keep_bytes: bool = True,
) -> None:
    """Registra bytes crudos/hex y captura cadenas con alta tasa imprimible."""
    if not bs:
        return
    pr, lo, n, run = ascii_stats(bs)
    ratio = pr / max(1, n)
    if keep_bytes or ratio >= 0.70 or n == 32:
        byte_cands.add(bs)
    if ratio >= 0.70 and n >= 6 and (run >= 5 or lo >= 5):
        notable.append((ratio, run, label, bs))
    if pr == n and 3 <= n <= 128:
        s_asc = bs.decode("ascii")
        str_cands.add(s_asc)
        if primary_cands is not None and n >= 6:
            primary_cands.add(s_asc)


def emit_int_array(
    arr: list[int], label: str, str_cands: set[str], byte_cands: set[bytes],
    notable: list[tuple[float, int, str, bytes]], primary_cands: set[str],
    is_primary: bool = False,
) -> dict[str, object]:
    """Convierte un arreglo de enteros en sus representaciones deterministas."""
    dec_concat = "".join(str(abs(x)) for x in arr)
    dec_bytes = decode_bigint_ascii(dec_concat)
    direct_bytes = bytes(int(x) % 256 for x in arr)
    a1z26_1 = "".join(chr(97 + (int(x) - 1) % 26) for x in arr)
    a1z26_0 = "".join(chr(97 + int(x) % 26) for x in arr)
    hex_direct = direct_bytes.hex()

    str_cands.update([dec_concat, a1z26_1, a1z26_0])
    if is_primary:
        str_cands.add(hex_direct)
        primary_cands.update([dec_concat, a1z26_1, a1z26_0])
    p_target = primary_cands if is_primary else None
    add_bytes_and_str(dec_bytes, f"{label}:dec->bytes", str_cands, byte_cands, notable, p_target, keep_bytes=is_primary)
    add_bytes_and_str(direct_bytes, f"{label}:direct_bytes", str_cands, byte_cands, notable, p_target, keep_bytes=is_primary)
    return {"dec_concat": dec_concat, "dec_bytes": dec_bytes, "direct_bytes": direct_bytes, "a1z26_1": a1z26_1, "a1z26_0": a1z26_0}


def section0_controls(soup: dict[str, str]) -> None:
    """[0] Controles positivos reales y prueba contrafactual de ablacion."""
    print("=" * 84)
    print("=== [0] CONTROLES POSITIVOS Y ABLACION CONTRAFACTUAL (/strict-compliance) ===")
    print("=" * 84)

    res_p2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
    assert res_p2 is not None and res_p2.get("racha") == 648, f"Fallo CTRL 1a: {res_p2}"
    print(f"  [CTRL 1a PASS] ct_phase2.txt ('causality') -> racha == {res_p2['racha']}")

    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
    assert res_p32 is not None and res_p32.get("racha") == 447, f"Fallo CTRL 1b: {res_p32}"
    print(f"  [CTRL 1b PASS] ct_phase32.txt (jacquefresco...) -> racha == {res_p32['racha']}")

    dec_agda, dec_cfob = decode_bigint_ascii(soup["agda"].translate(TRANS_DEC)), decode_bigint_ascii(soup["cfob"].translate(TRANS_DEC))
    dec_abba1, dec_abba2 = decode_abba_bytes(soup["abba1"]), decode_abba_bytes(soup["abba2"])
    assert dec_agda == b"lastwordsbeforearchichoice" and dec_cfob == b"thispassword"
    assert dec_abba1 == b"matrixsumlist" and dec_abba2 == b"enter"
    print(f"  [CTRL 2 PASS] Decodificadores nativos: agda(63)->{dec_agda} (26/26), cfob(29)->{dec_cfob} (12/12), abba1(104)->{dec_abba1} (13/13), abba2(40)->{dec_abba2} (5/5)")

    agda_digs = soup["agda"].translate(TRANS_DEC)
    mut_pos = 10
    mut_char = "9" if agda_digs[mut_pos] != "9" else "1"
    pr_mut, lo_mut, n_mut, _ = ascii_stats(decode_bigint_ascii(agda_digs[:mut_pos] + mut_char + agda_digs[mut_pos + 1 :]))
    assert pr_mut < 15

    shuf = list(agda_digs)
    random.Random(42).shuffle(shuf)
    pr_shuf, lo_shuf, n_shuf, _ = ascii_stats(decode_bigint_ascii("".join(shuf)))
    assert pr_shuf < 15
    print(f"  [ABL 1 PASS] Mutacion 1 digito en agda[10] ('{agda_digs[mut_pos]}'->'{mut_char}') rompe ASCII 26/26 -> {pr_mut}/{n_mut} (a..z: {lo_mut}/{n_mut}); shuffle aleatorio -> {pr_shuf}/{n_shuf} (a..z: {lo_shuf}/{n_shuf}). Cero sobreajuste.")


def section1_matrixsumlist(
    soup: dict[str, str], str_cands: set[str], byte_cands: set[bytes], primary_cands: set[str]
) -> None:
    """[1] FRENTE 1: Operador literal matrixsumlist (8x13) sobre dbbi (7x13)."""
    print("\n" + "=" * 84)
    print("=== [1] FRENTE 1: OPERADOR LITERAL matrixsumlist (8x13) SOBRE dbbi (7x13) ===")
    print("=" * 84)

    dbbi, abba1 = soup["dbbi"], soup["abba1"]
    notable: list[tuple[float, int, str, bytes]] = []
    d_19 = np.array([ord(c) - 96 for c in dbbi], dtype=np.int64)
    d_08 = np.array([ord(c) - 97 for c in dbbi], dtype=np.int64)
    d_maps = {
        "1..9": d_19, "0..8": d_08, "par%2": d_19 % 2,
        "primos": np.array([1 if c in PRIME_SET else 0 for c in dbbi], dtype=np.int64),
    }

    a_bits = np.array([0 if c == "a" else 1 for c in abba1], dtype=np.int64)
    a_bp = a_bits.reshape(13, 8).T  # 8 planos de bit x 13 columnas ('matrixsumlist')
    a_rm = a_bits.reshape(8, 13)
    assert bytes(int("".join(str(int(b)) for b in a_bp[:, c]), 2) for c in range(13)) == b"matrixsumlist"

    msl_bytes = np.array([ord(c) for c in MSL_STR], dtype=np.int64)
    msl_025 = np.array([ord(c) - 97 for c in MSL_STR], dtype=np.int64)
    msl_126 = np.array([ord(c) - 96 for c in MSL_STR], dtype=np.int64)
    print(f"  msl_bytes (ASCII): {msl_bytes.tolist()}")

    for mname, vec in d_maps.items():
        D = vec.reshape(7, 13)
        col_sums, row_sums = D.sum(axis=0).tolist(), D.sum(axis=1).tolist()
        diag_all = [int(np.trace(D, offset=k)) for k in range(-6, 13)]
        anti_all = [int(np.trace(np.fliplr(D), offset=k)) for k in range(-6, 13)]
        diag_cyc = [int(sum(D[r, (r + c0) % 13] for r in range(7))) for c0 in range(13)]
        anti_cyc = [int(sum(D[r, (c0 - r) % 13] for r in range(7))) for c0 in range(13)]
        is_num = mname in ("1..9", "0..8")

        print(f"\n  [D7x13 ({mname})]")
        print(f"    col_sums (13): {col_sums} (sum={sum(col_sums)})")
        print(f"    row_sums ( 7): {row_sums}")
        if is_num:
            print(f"    diag_all (19): {diag_all}")
            print(f"    anti_all (19): {anti_all}")
            print(f"    diag_cyc (13): {diag_cyc}")
            print(f"    anti_cyc (13): {anti_cyc}")

        base_arrays = [
            (f"{mname}_col_sums", col_sums, is_num), (f"{mname}_row_sums", row_sums, is_num),
            (f"{mname}_row+col", row_sums + col_sums, is_num), (f"{mname}_col+row", col_sums + row_sums, False),
        ]
        if is_num:
            base_arrays += [
                (f"{mname}_diag19", diag_all, True), (f"{mname}_anti19", anti_all, False),
                (f"{mname}_diag_cyc13", diag_cyc, True), (f"{mname}_anti_cyc13", anti_cyc, False),
            ]
        for tag, arr, is_p in base_arrays:
            emit_int_array(arr, tag, str_cands, byte_cands, notable, primary_cands, is_primary=is_p)

        cs = np.array(col_sums, dtype=np.int64)
        ops = [
            ("msl_bytes-col", (msl_bytes - cs).tolist(), True),
            ("msl_bytes+col", (msl_bytes + cs).tolist(), True),
            ("col-msl_bytes", (cs - msl_bytes).tolist(), False),
            ("(msl_bytes-col)%26", ((msl_bytes - cs) % 26).tolist(), False),
            ("(msl_bytes+col)%26", ((msl_bytes + cs) % 26).tolist(), False),
            ("(msl_025-col)%26", ((msl_025 - cs) % 26).tolist(), True),
            ("(msl_025+col)%26", ((msl_025 + cs) % 26).tolist(), True),
            ("(msl_126-col)%26", ((msl_126 - cs) % 26).tolist(), False),
            ("(msl_126+col)%26", ((msl_126 + cs) % 26).tolist(), False),
            ("msl_bytes^col", (msl_bytes ^ cs).tolist(), True),
        ]
        for oname, oarr, want_print in ops:
            is_p_op = is_num and oname in ("msl_bytes-col", "(msl_025-col)%26", "msl_bytes^col")
            res_rep = emit_int_array(oarr, f"{mname}:{oname}", str_cands, byte_cands, notable, primary_cands, is_primary=is_p_op)
            if is_num and want_print:
                print(
                    f"    {oname:18s}: {oarr} -> bytes={res_rep['direct_bytes']!r} "
                    f"| a0='{res_rep['a1z26_0']}' | a1='{res_rep['a1z26_1']}'"
                )

        # Nota: T_7x8 = D @ A.T = S_8x7.T, por lo que S_8x7.T.flatten() cubre T_7x8 row-major
        a_list = [("A_bitplanes", a_bp), ("A_rowmajor", a_rm)] + ([("1-A_bitplanes", 1 - a_bp)] if is_num else [])
        for aname, A in a_list:
            S_8x7 = A @ D.T
            if mname == "1..9" and aname in ("A_bitplanes", "A_rowmajor"):
                print(f"    {aname} @ D.T (8x7) row_sums={S_8x7.sum(axis=1).tolist()} col_sums={S_8x7.sum(axis=0).tolist()}")
                if aname == "A_bitplanes":
                    print("    Matriz S_8x7 (A_bitplanes @ D7x13[1..9].T):")
                    for r in range(8):
                        print(f"      bit{7-r}: {S_8x7[r].tolist()}")
            tag = f"{mname}:{aname}:S8x7"
            is_abp = is_num and aname == "A_bitplanes"
            if is_num and aname != "1-A_bitplanes":
                emit_int_array(S_8x7.flatten().tolist(), f"{tag}_flat", str_cands, byte_cands, notable, primary_cands)
                emit_int_array(S_8x7.T.flatten().tolist(), f"{tag}_T7x8_flat", str_cands, byte_cands, notable, primary_cands)
            emit_int_array(S_8x7.sum(axis=1).tolist(), f"{tag}_rsum", str_cands, byte_cands, notable, primary_cands, is_primary=is_abp)
            emit_int_array(S_8x7.sum(axis=0).tolist(), f"{tag}_csum", str_cands, byte_cands, notable, primary_cands, is_primary=is_abp)

    notable.sort(key=lambda t: (t[0], t[1]), reverse=True)
    print("\n  Top salidas imprimibles en FRENTE 1 (ratio >= 0.70):")
    for ratio, run, lbl, bs in notable[:12]:
        print(f"    [{lbl:36s}] len={len(bs):2d} pr={ratio*100:5.1f}% run={run:2d} -> {bs!r}")


def section2_mirror63(
    soup: dict[str, str], str_cands: set[str], byte_cands: set[bytes], primary_cands: set[str]
) -> None:
    """[2] FRENTE 2: Espejo exacto 63 tokens (dbbi) <-> 63 digitos (agda) y 26B lastwords."""
    print("\n" + "=" * 84)
    print("=== [2] FRENTE 2: ESPEJO EXACTO 63 TOKENS (dbbi) <-> 63 DIGITOS (agda) ===")
    print("=" * 84)

    dbbi, agda = soup["dbbi"], soup["agda"]
    agda_digits = [int(c) for c in agda.translate(TRANS_DEC)]
    tok63 = tokenize_dbbi(dbbi)
    assert len(tok63) == 63 and len(agda_digits) == 63

    first_idx0: dict[str, int] = {}
    for t in tok63:
        if t not in first_idx0:
            first_idx0[t] = len(first_idx0)
    sorted_idx0 = {t: i for i, t in enumerate(sorted(set(tok63)))}
    freq_idx0 = {t: i for i, (t, _) in enumerate(Counter(tok63).most_common())}
    print(f"  Tokens en dbbi: {len(tok63)} | Unicos: {len(first_idx0)} | Primeros 12: {tok63[:12]}")
    print(f"  agda_digits:    {''.join(map(str, agda_digits))}")

    def v19(c: str) -> int: return ord(c) - 96
    def v08(c: str) -> int: return ord(c) - 97

    mappings_09 = {
        "sum19_m10": [sum(v19(c) for c in t) % 10 for t in tok63],
        "prod19_m10": [v19(t[0]) if len(t) == 1 else (v19(t[0]) * v19(t[1])) % 10 for t in tok63],
        "absdiff19": [v19(t[0]) if len(t) == 1 else abs(v19(t[0]) - v19(t[1])) for t in tok63],
        "diff19_m10": [v19(t[0]) if len(t) == 1 else (v19(t[0]) - v19(t[1])) % 10 for t in tok63],
        "revdiff19_m10": [v19(t[0]) if len(t) == 1 else (v19(t[1]) - v19(t[0])) % 10 for t in tok63],
        "base9_19_m10": [v19(t[0]) if len(t) == 1 else (v19(t[0]) * 9 + v19(t[1])) % 10 for t in tok63],
        "first19": [v19(t[0]) for t in tok63],
        "second19": [v19(t[-1]) for t in tok63],
        "be0_second19": [0 if t == "be" else v19(t[-1]) for t in tok63],
        "sum08_m10": [sum(v08(c) for c in t) % 10 for t in tok63],
        "prod08_m10": [v08(t[0]) if len(t) == 1 else (v08(t[0]) * v08(t[1])) % 10 for t in tok63],
        "absdiff08": [v08(t[0]) if len(t) == 1 else abs(v08(t[0]) - v08(t[1])) for t in tok63],
        "base9_08_m10": [v08(t[0]) if len(t) == 1 else (v08(t[0]) * 9 + v08(t[1])) % 10 for t in tok63],
        "first_app0_m10": [first_idx0[t] % 10 for t in tok63],
        "first_app1_m10": [(first_idx0[t] + 1) % 10 for t in tok63],
        "sorted0_m10": [sorted_idx0[t] % 10 for t in tok63],
        "freq0_m10": [freq_idx0[t] % 10 for t in tok63],
    }

    lw_bytes, lw_025 = LASTWORDS.encode("ascii"), [ord(c) - 97 for c in LASTWORDS]
    ranked_bigint: list[tuple[int, int, str, bytes]] = []
    notable_lw: list[tuple[int, int, str, bytes]] = []
    for mname, vec in mappings_09.items():
        for k in (-1, 0, 1):
            dec_s = "".join(str((vec[j] + k * agda_digits[j]) % 10) for j in range(63))
            bs = decode_bigint_ascii(dec_s)
            pr, _, _, run = ascii_stats(bs)
            ranked_bigint.append((pr, run, f"{mname}(k={k:+d})", bs))
            str_cands.add(dec_s)
            if k == 0 or pr >= 13: byte_cands.add(bs)
            if pr >= 14: primary_cands.add(dec_s)
            if len(bs) == 26:
                for op_lbl, op_bs in [
                    ("xor_lw", bytes(bs[j] ^ lw_bytes[j] for j in range(26))),
                    ("sub_lw", bytes((bs[j] - lw_bytes[j]) % 256 for j in range(26))),
                    ("add_lw", bytes((bs[j] + lw_bytes[j]) % 256 for j in range(26))),
                    ("lw-bs", bytes((lw_bytes[j] - bs[j]) % 256 for j in range(26))),
                ]:
                    opr, _, _, orun = ascii_stats(op_bs)
                    if opr >= 15:
                        byte_cands.add(op_bs)
                        notable_lw.append((opr, orun, f"{mname}(k={k:+d}):{op_lbl}", op_bs))

    maps_wide = {
        "first_idx0(0..18)": [first_idx0[t] for t in tok63],
        "first_idx1(1..19)": [first_idx0[t] + 1 for t in tok63],
        "sorted_idx0(0..18)": [sorted_idx0[t] for t in tok63],
        "freq_idx0(0..18)": [freq_idx0[t] for t in tok63],
        "sum19_raw(1..18)": [sum(v19(c) for c in t) for t in tok63],
        "vic_straddle(1..27)": [v19(t[0]) if len(t) == 1 else (9 + v19(t[1]) if t[0] == "b" else 18 + v19(t[1])) for t in tok63],
    }

    print("\n  Operaciones token-a-token (63 tokens) contra lastwords (26B) e indices:")
    for wname, wvec in maps_wide.items():
        s_sub = "".join(chr(97 + (lw_025[j % 26] - wvec[j]) % 26) for j in range(63))
        s_add = "".join(chr(97 + (lw_025[j % 26] + wvec[j]) % 26) for j in range(63))
        primary_cands.update([s_sub[:26], s_add[:26]])
        str_cands.update([s_sub, s_add, s_sub[:26], s_add[:26]])
        for lbl, b_out in [
            ("xor", bytes(lw_bytes[j % 26] ^ wvec[j] for j in range(63))),
            ("sub", bytes((lw_bytes[j % 26] - wvec[j]) % 256 for j in range(63))),
            ("add", bytes((lw_bytes[j % 26] + wvec[j]) % 256 for j in range(63))),
        ]:
            byte_cands.add(b_out)
            byte_cands.add(b_out[:26])
            pr, _, _, run = ascii_stats(b_out)
            if pr >= 55:
                notable_lw.append((pr, run, f"{wname}:{lbl}63", b_out))
        print(f"    [{wname:19s}] lw-tok mod26[:26]='{s_sub[:26]}' | lw+tok mod26[:26]='{s_add[:26]}'")

    for lbl, vec_i in [("first_idx0_concat", maps_wide["first_idx0(0..18)"]), ("first_idx1_concat", maps_wide["first_idx1(1..19)"])]:
        ds = "".join(str(x) for x in vec_i)
        bs = decode_bigint_ascii(ds)
        pr, _, _, run = ascii_stats(bs)
        ranked_bigint.append((pr, run, lbl, bs))
        str_cands.add(ds)
        byte_cands.add(bs)

    ranked_bigint.sort(key=lambda t: (t[0], t[1], len(t[3])), reverse=True)
    print("\n  Top 10 decodificaciones BigInt->Hex->ASCII en 63 tokens (vs agda = 26/26):")
    for pr, run, lbl, bs in ranked_bigint[:10]:
        print(f"    [{lbl:26s}] pr={pr:2d}/{len(bs):2d} ({pr*100/max(1,len(bs)):4.1f}%) run={run:2d} -> {bs!r}")

    notable_lw.sort(key=lambda t: (t[0], t[1]), reverse=True)
    print("\n  Top cruces byte-a-byte contra lastwordsbeforearchichoice (26B / 63B):")
    for pr, run, lbl, bs in notable_lw[:8]:
        print(f"    [{lbl:32s}] pr={pr:2d}/{len(bs):2d} run={run:2d} -> {bs[:40]!r}")


def section3_genesis_spiral_m91(
    soup: dict[str, str], str_cands: set[str], byte_cands: set[bytes], primary_cands: set[str]
) -> None:
    """[3] FRENTE 3: Genesis 14x14 (det=-86, tr=7), Espiral 91 ceros, triu/tril 91 y M91."""
    print("\n" + "=" * 84)
    print("=== [3] FRENTE 3: GENESIS 14x14 (det=-86, tr=7), ESPIRAL 91 CEROS Y M91 ===")
    print("=" * 84)

    dbbi = soup["dbbi"]
    assert len(dbbi) == 91 and len(M91) == 91
    G14 = np.array(GENESIS_14X14, dtype=np.int64)
    det_g, tr_g = round(float(np.linalg.det(G14.astype(float)))), int(np.trace(G14))
    assert det_g == -86 and tr_g == 7

    hj_txt = (BASE_DIR / "hj_content_matrix.js").read_text(encoding="utf-8")
    hj_data = json.loads(re.search(r"export const MATRIX = (\{.*\});", hj_txt).group(1))
    assert hj_data["grid"] == GENESIS_14X14
    sp192 = [tuple(rc) for rc in hj_data["spiral"][:192]]
    zero_coords = [(r, c) for r, c in sp192 if G14[r, c] == 0]
    assert sum(int(G14[r, c]) for r, c in sp192) == 101 and len(zero_coords) == 91
    print(f"  GENESIS_14X14 verificado: det={det_g}, trace={tr_g}, ones_total={int(G14.sum())}/196")
    print(f"  Espiral 192 pasos: 101 unos, 91 ceros (ultimas 4 celdas={hj_data['spiral'][192:]})")

    d08, d19, m025 = [ord(c) - 97 for c in dbbi], [ord(c) - 96 for c in dbbi], [ord(c) - 97 for c in M91]
    s0 = "".join(chr(97 + (d08[i] - m025[i]) % 26) for i in range(91))

    print(f"\n  [3.1] M91 <-> dbbi:")
    print(f"    s0 = (dbbi_08 - M91) % 26: '{s0}'")
    for name, expr in [
        ("s0", s0),
        ("M91-dbbi_08", "".join(chr(97 + (m025[i] - d08[i]) % 26) for i in range(91))),
        ("M91+dbbi_08", "".join(chr(97 + (m025[i] + d08[i]) % 26) for i in range(91))),
        ("M91-dbbi_19", "".join(chr(97 + (m025[i] - d19[i]) % 26) for i in range(91))),
        ("M91+dbbi_19", "".join(chr(97 + (m025[i] + d19[i]) % 26) for i in range(91))),
    ]:
        str_cands.add(expr)
        primary_cands.add(expr)
        if name != "s0":
            print(f"    {name:14s}: '{expr}'")

    wall_idx = [r * 13 + c for c in (4, 6, 10) for r in range(7)]
    nonwall_idx = [i for i in range(91) if (i % 13) not in {4, 6, 10}]
    eichia_idx = [i for i in wall_idx if dbbi[i] != "b"]
    eichia_str = "".join(dbbi[i] for i in eichia_idx)
    eichia_vals = [ord(c) - 96 for c in eichia_str]
    assert eichia_str == "eichia" and eichia_vals == [5, 9, 3, 8, 9, 1]

    s0_walls, m91_walls = "".join(s0[i] for i in wall_idx), "".join(M91[i] for i in wall_idx)
    s0_clean70, m91_clean70 = "".join(s0[i] for i in nonwall_idx), "".join(M91[i] for i in nonwall_idx)
    s0_eichia, m91_eichia = "".join(s0[i] for i in eichia_idx), "".join(M91[i] for i in eichia_idx)
    m91_ev, s0_ev = "".join(M91[v] for v in eichia_vals), "".join(s0[v] for v in eichia_vals)
    primary_cands.update([s0_walls, m91_walls, s0_clean70, m91_clean70, s0_eichia, m91_eichia, m91_ev, s0_ev])
    str_cands.update([s0_walls, m91_walls, s0_clean70, m91_clean70, s0_eichia, m91_eichia, m91_ev, s0_ev])

    print(f"    Muros C04,C06,C10 (21) en s0 : '{s0_walls}' | en M91: '{m91_walls}'")
    print(f"    clean70 (70)           en s0 : '{s0_clean70}'")
    print(f"    6 no-'b' ('{eichia_str}'={eichia_vals}) pos={eichia_idx}: s0='{s0_eichia}', M91='{m91_eichia}'")
    print(f"    M91[eichia]                  : '{m91_ev}' | s0[eichia]: '{s0_ev}'")

    zero_rm, zero_cm = sorted(zero_coords), sorted(zero_coords, key=lambda rc: (rc[1], rc[0]))
    sp_to_i = {pos: i for i, pos in enumerate(zero_coords)}
    rm_to_i = {pos: i for i, pos in enumerate(zero_rm)}
    sp2rm, sp2cm, rm2sp = [sp_to_i[p] for p in zero_rm], [sp_to_i[p] for p in zero_cm], [rm_to_i[p] for p in zero_coords]

    print("\n  [3.2] Proyeccion sobre los 91 Ceros de la Espiral:")
    for src_name, src in [("dbbi", dbbi), ("s0", s0), ("M91", M91)]:
        out_rm, out_cm, out_inv = "".join(src[i] for i in sp2rm), "".join(src[i] for i in sp2cm), "".join(src[i] for i in rm2sp)
        primary_cands.update([out_rm, out_inv])
        str_cands.update([out_rm, out_cm, out_inv])
        print(f"    {src_name:4s} sp->rowmajor: '{out_rm[:45]}...' | rm->sp: '{out_inv[:45]}...'")

    iu, il = np.triu_indices(14, k=1), np.tril_indices(14, k=-1)
    triu_b, tril_tb, tril_b = G14[iu], G14.T[iu], G14[il]
    masks_91 = [
        ("triu==1", triu_b == 1), ("triu==0", triu_b == 0),
        ("tril_T==1", tril_tb == 1), ("tril_T==0", tril_tb == 0),
        ("tril==1", tril_b == 1), ("tril==0", tril_b == 0),
        ("sym(triu==tril_T)", triu_b == tril_tb), ("asym(triu!=tril_T)", triu_b != tril_tb),
        ("sym_both_1(26)", (triu_b == 1) & (tril_tb == 1)), ("sym_both_0(23)", (triu_b == 0) & (tril_tb == 0)),
        ("asym_10(15)", (triu_b == 1) & (tril_tb == 0)), ("asym_01(27)", (triu_b == 0) & (tril_tb == 1)),
    ]

    print("\n  [3.3] Superposicion sobre Triangulos Estrictos 14x14 (C(14,2) = 91 celdas):")
    print(f"    Conteos exactos: triu(1/0)={int(triu_b.sum())}/{91-int(triu_b.sum())}, "
          f"tril(1/0)={int(tril_b.sum())}/{91-int(tril_b.sum())}, "
          f"sym/asym={int((triu_b==tril_tb).sum())}/{int((triu_b!=tril_tb).sum())}")

    notable_f3: list[tuple[float, int, str, bytes]] = []
    for mlabel, mask in masks_91:
        idxs = [i for i in range(91) if mask[i]]
        ext_dbbi, ext_s0, ext_m91 = "".join(dbbi[i] for i in idxs), "".join(s0[i] for i in idxs), "".join(M91[i] for i in idxs)
        ext_d19, ext_d08 = ext_dbbi.translate(TRANS_DEC), "".join(str(ord(c) - 97) for c in ext_dbbi)
        if mlabel in ("triu==1", "triu==0", "tril==1", "sym(triu==tril_T)", "sym_both_1(26)", "sym_both_0(23)"):
            primary_cands.update([ext_dbbi, ext_s0])
        str_cands.update([ext_dbbi, ext_s0, ext_m91, ext_d19, ext_d08])
        add_bytes_and_str(decode_bigint_ascii(ext_d19), f"{mlabel}:b19", str_cands, byte_cands, notable_f3, keep_bytes=False)
        add_bytes_and_str(decode_bigint_ascii(ext_d08), f"{mlabel}:b08", str_cands, byte_cands, notable_f3, keep_bytes=False)
        print(f"    [{mlabel:18s}] n={len(idxs):2d} | dbbi='{ext_dbbi}' | s0='{ext_s0}'")

    U_14 = np.zeros((14, 14), dtype=np.int64)
    U_14[iu] = np.array(d19, dtype=np.int64)
    Z_14 = np.zeros((14, 14), dtype=np.int64)
    for idx, (r, c) in enumerate(zero_coords):
        Z_14[r, c] = d19[idx]
    for mat_lbl, M_mat in [("G@U14", G14 @ U_14), ("U14@G", U_14 @ G14), ("G@Z14", G14 @ Z_14), ("Z14@G", Z_14 @ G14)]:
        is_main = mat_lbl in ("G@U14", "G@Z14")
        emit_int_array(M_mat.sum(axis=1).tolist(), f"{mat_lbl}_rsum", str_cands, byte_cands, notable_f3, primary_cands, is_primary=is_main)
        emit_int_array(M_mat.sum(axis=0).tolist(), f"{mat_lbl}_csum", str_cands, byte_cands, notable_f3, primary_cands, is_primary=is_main)
        emit_int_array(np.diag(M_mat).tolist(), f"{mat_lbl}_diag", str_cands, byte_cands, notable_f3, primary_cands)


def section4_oracle(
    str_cands: set[str], byte_cands: set[bytes], primary_cands: set[str]
) -> tuple[int, int, int, float]:
    """[4] Construye pool acotado (~1500-2500) y verifica contra Oraculo AES y SECP256K1."""
    print("\n" + "=" * 84)
    print("=== [4] VERIFICACION CRIPTOGRAFICA EN ORACULO AES (gsmg_oracle.py) ===")
    print("=" * 84)

    pws: set[bytes] = set()
    secp_hits = 0

    for b in sorted(byte_cands):
        if len(b) == 32:
            ok, wname = gsmg_oracle.check_secp256k1_privkey(b)
            if ok:
                secp_hits += 1
                print(f"  [SECP256K1 HIT!] {wname} raw={b.hex()}")
        if 1 <= len(b) <= 200:
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    for s in sorted(str_cands):
        if 1 <= len(s) <= 200:
            b = s.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    for s in sorted(primary_cands):
        if not s or len(s) > 150:
            continue
        b = s.encode("utf-8", errors="ignore")
        pws.add(hashlib.md5(b).hexdigest().encode("ascii"))
        for comb in (COSMIC_PREFIX + s, s + COSMIC_PREFIX, LASTWORDS + s, s + LASTWORDS):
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
    print(f"  Oraculo completado en {dt_eval:.2f}s | AES Hits={hits} | SECP256K1 Hits={secp_hits}")
    return len(pw_list), len(pw_list) * len(cts) * 2, hits, dt_eval


def main() -> None:
    t0 = time.time()
    print("Hola jahm1997!")
    soup = load_soup()
    section0_controls(soup)

    str_cands: set[str] = set()
    byte_cands: set[bytes] = set()
    primary_cands: set[str] = set()

    section1_matrixsumlist(soup, str_cands, byte_cands, primary_cands)
    section2_mirror63(soup, str_cands, byte_cands, primary_cands)
    section3_genesis_spiral_m91(soup, str_cands, byte_cands, primary_cands)
    n_pws, n_evals, hits, dt_eval = section4_oracle(str_cands, byte_cands, primary_cands)

    print("\n" + "=" * 84)
    print(f"EXP 583 FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} | Evals={n_evals} ({dt_eval:.2f}s) | Hits={hits}")
    print("=" * 84)


if __name__ == "__main__":
    main()
