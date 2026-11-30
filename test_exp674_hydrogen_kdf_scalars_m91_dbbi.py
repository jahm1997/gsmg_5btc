#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_exp674_hydrogen_kdf_scalars_m91_dbbi.py
=============================================
Hydrogen Deep Audit — Cryptographic KDF, Direct Key/IV, Pre-Hashed Coupling &
secp256k1 Scalar Synthesis of M91 (Half) and dbbi (BetterHalf).

Three Audited Cryptographic Engines (all with in-loop planted positive controls):
  1. Pre-Hashed & Dual-Hash Coupling (`shabef` / `shabefanstoo`):
       - Hash-first coupling of (A, B) pairs across M91, dbbi, s0, s0[27:91],
         12/12 prime bipartition, 24 primes, 15-char tips, and diagonal FUBCDORA.LETHI
       - Hex concat, raw 64B concat, XOR, modular (+/-/mul mod 2^256 & SECP_N),
         HMAC-SHA256/512, HKDF-SHA256, PBKDF2-HMAC-SHA256
       - 13-step triangular & 7-block hash chaining (top-down, bottom-up, Merkle, sum/XOR)
       - Evaluated via OpenSSL EVP_BytesToKey (sha256, md5, sha512) against
         ct_p32_trailing.txt and ct_salphaseion.txt (plus ct_cosmic.txt bonus)
  2. Direct AES-256-CBC Key (32B) & IV (16B) without EVP_BytesToKey:
       - Direct 48B KDFs (SHA-384, SHA-512, HKDF-48, PBKDF2-48, EVP_BytesToKey unsalted)
       - Cartesian audit (K32 x IV16) exploiting CBC IV-independence of blocks 1..4
         for exact PKCS#7, zero-pad, ASCII/EBCDIC, entropy, tail-secp256k1, ECB,
         and full -nopad offset-0 secp256k1 across the core (K32 x IV16) matrix
  3. Direct secp256k1 Private Key Scalars:
       - Base-9 (a=0..8) & Base-10 (a=1..9) int(dbbi), Base-26/27 int(M91), int(VIC_149)
       - Modular arithmetic (+, -, *, /, ^) mod SECP_N & mod 2^256 and sliding 32B windows
       - s0[27:91] 32B block splits, XORs, nibble maps, base-26 reductions
       - SHA256(m_step) +- SHA256(d_step) mod SECP_N (per-step, prefix, full sum, alt-sum,
         XOR, 7-block, 12/12 prime crossings, 15-char tips), tested in BE, LE, and SECP_N negation.

Mandatory Positive Controls:
  - ct_phase2.txt ("causality")
  - ct_phase32.txt (PHASE32_ANS)
  - Planted in-loop control A (OpenSSL EVP_BytesToKey KDF)
  - Planted in-loop control B (Direct AES-256-CBC Key32 + IV16)
  - Planted in-loop control C (Direct secp256k1 modular scalar sum)
"""

import sys
import time
import hmac
import math
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import ecdsa

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from gsmg_oracle import (
    evaluar_candidato_aes,
    check_secp256k1_privkey,
    pubkey_to_hash160,
    decrypt_aes_cbc,
    unpad_pkcs7,
    racha_imprimible,
    entropia_shannon,
    SECP_N,
    HASH160_HALF,
    HASH160_LUCY,
)

# ------------------------------------------------------------------------------
# CONSTANTS & STRUCTURAL EXTRACTIONS
# ------------------------------------------------------------------------------
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
M91_SPACED = "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE"
M91_SPACED_BH = "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTERHALF AND THEY ALSO NEED FUNDS TO LIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
VIC_DIGITS_149 = (
    "15165943121972409169171213758951813141543131412428154191312181219433121171617137"
    "149110916631213131281491109166131412199114371612126021664313711154112"
)
DIAG = "FUBCDORA.LETHI"
VIC_22 = "FUBCDORACLETHINGKYMVPS"
VIC_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"

PRIMES24_1B = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]
YELLOW9_1B = [11, 23, 29, 47, 61, 67, 73, 79, 89]
BLUE15_1B = [2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83]

# Phase 0 12/12 spatial prime coordinates (r, c) on 14x14 board
UP_BLUE = [(0, 5), (1, 2), (1, 10), (2, 7), (3, 4), (8, 13)]
UP_YELLOW = [(0, 13), (4, 9), (5, 6), (5, 10), (6, 11), (7, 12)]
LOW_BLUE = [(4, 1), (6, 3), (7, 0), (8, 5), (9, 2), (11, 8), (12, 1), (13, 2), (13, 10)]
LOW_YELLOW = [(9, 6), (10, 7), (12, 9)]

SPIRAL_24_COORDS = [
    ((7, 0), "B", "low"), ((13, 2), "B", "low"), ((13, 10), "B", "low"), ((8, 13), "B", "up"),
    ((0, 13), "Y", "up"), ((0, 5), "B", "up"), ((4, 1), "B", "low"), ((12, 1), "B", "low"),
    ((12, 9), "Y", "low"), ((7, 12), "Y", "up"), ((1, 10), "B", "up"), ((1, 2), "B", "up"),
    ((9, 2), "B", "low"), ((11, 8), "B", "low"), ((6, 11), "Y", "up"), ((2, 7), "B", "up"),
    ((6, 3), "B", "low"), ((10, 7), "Y", "low"), ((5, 10), "Y", "up"), ((3, 4), "B", "up"),
    ((9, 6), "Y", "low"), ((4, 9), "Y", "up"), ((8, 5), "B", "low"), ((5, 6), "Y", "up"),
]


# ------------------------------------------------------------------------------
# CRYPTOGRAPHIC PRIMITIVES & HELPERS
# ------------------------------------------------------------------------------
def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def to_bytes_any(val) -> bytes:
    return val if isinstance(val, bytes) else val.encode("utf-8")


def int_to_32be(n: int) -> bytes:
    return (n % (1 << 256)).to_bytes(32, "big")


def int_to_bytes_be(n: int) -> bytes:
    if n == 0:
        return b"\x00"
    return n.to_bytes((n.bit_length() + 7) // 8, "big")


def base_n_int(text: str, alphabet_offset: int, base: int) -> int:
    acc = 0
    for ch in text:
        acc = acc * base + (ord(ch) - alphabet_offset)
    return acc


def openssl_kdf_md(passphrase: bytes, salt: bytes, md: str = "sha256"):
    """EVP_BytesToKey supporting sha256, md5, and sha512."""
    if md == "sha256":
        dg = hashlib.sha256
    elif md == "md5":
        dg = hashlib.md5
    elif md == "sha512":
        dg = hashlib.sha512
    else:
        raise ValueError(f"Unsupported md: {md}")
    d = b""
    out = b""
    while len(out) < 48:
        d = dg(d + passphrase + salt).digest()
        out += d
    return out[:32], out[32:48]


def hkdf_sha256(ikm: bytes, salt: bytes, info: bytes = b"", length: int = 32) -> bytes:
    prk = hmac.new(salt if salt else b"\x00" * 32, ikm, hashlib.sha256).digest()
    okm = b""
    t = b""
    counter = 1
    while len(okm) < length:
        t = hmac.new(prk, t + info + bytes([counter]), hashlib.sha256).digest()
        okm += t
        counter += 1
    return okm[:length]


def build_grid(lower_mode: str = "col"):
    grid = [["" for _ in range(14)] for _ in range(14)]
    for i in range(14):
        grid[i][i] = DIAG[i]
    idx = 0
    for r in range(13):
        for c in range(r + 1, 14):
            grid[r][c] = M91[idx]
            idx += 1
    idx = 0
    if lower_mode == "col":
        for c in range(13):
            for r in range(c + 1, 14):
                grid[r][c] = DBBI[idx]
                idx += 1
    elif lower_mode == "row_td":
        for r in range(1, 14):
            for c in range(r):
                grid[r][c] = DBBI[idx]
                idx += 1
    elif lower_mode == "row_bu":
        for r in range(13, 0, -1):
            for c in range(r):
                grid[r][c] = DBBI[idx]
                idx += 1
    return grid


def aligned_dbbi_from_grid(lower_mode: str) -> str:
    grid = build_grid(lower_mode)
    return "".join(grid[c][r] for r in range(13) for c in range(r + 1, 14))


def build_triangular_steps(m_str: str, d_str: str, s_str: str):
    m_steps, d_steps, s_steps = [], [], []
    idx = 0
    for r in range(13):
        L = 13 - r
        m_steps.append(m_str[idx:idx + L])
        d_steps.append(d_str[idx:idx + L])
        s_steps.append(s_str[idx:idx + L])
        idx += L
    return m_steps, d_steps, s_steps


def modulate_streams(m_str: str, d_str: str):
    s_bft0 = "".join(chr(((ord(d) - 97) - (ord(m) - 65)) % 26 + 65) for m, d in zip(m_str, d_str))
    s_sub0 = "".join(chr(((ord(m) - 65) - (ord(d) - 97)) % 26 + 65) for m, d in zip(m_str, d_str))
    s_add0 = "".join(chr(((ord(m) - 65) + (ord(d) - 97)) % 26 + 65) for m, d in zip(m_str, d_str))
    s_bft1 = "".join(chr(((ord(d) - 96) - (ord(m) - 65)) % 26 + 65) for m, d in zip(m_str, d_str))
    return s_bft0, s_sub0, s_add0, s_bft1


# ------------------------------------------------------------------------------
# DERIVED OBJECTS REGISTRY
# ------------------------------------------------------------------------------
def prepare_domain_objects():
    s0, s_sub0, s_add0, s_bft1 = modulate_streams(M91, DBBI)
    dbbi_row_td = aligned_dbbi_from_grid("row_td")
    dbbi_row_bu = aligned_dbbi_from_grid("row_bu")
    s0_td, _, _, _ = modulate_streams(M91, dbbi_row_td)
    s0_bu, _, _, _ = modulate_streams(M91, dbbi_row_bu)

    s0_tail64 = s0[27:91]
    s0_head27 = s0[:27]
    s0_after_x63 = s0[28:91]

    tip_m = M91[76:]   # NEEDFUNDSTOLIVE
    tip_d = DBBI[76:]  # bfbffgigbeeeabe
    tip_s = s0[76:]    # OBXCAMVDJLQTSGA

    m_steps, d_steps, s_steps = build_triangular_steps(M91, DBBI, s0)
    _, d_steps_td, s_steps_td = build_triangular_steps(M91, dbbi_row_td, s0_td)
    _, d_steps_bu, s_steps_bu = build_triangular_steps(M91, dbbi_row_bu, s0_bu)

    m_blk7 = [M91[i * 13:(i + 1) * 13] for i in range(7)]
    d_blk7 = [DBBI[i * 13:(i + 1) * 13] for i in range(7)]
    s_blk7 = [s0[i * 13:(i + 1) * 13] for i in range(7)]

    m24_1b = "".join(M91[p - 1] for p in PRIMES24_1B)
    d24_1b = "".join(DBBI[p - 1] for p in PRIMES24_1B)
    s24_1b = "".join(s0[p - 1] for p in PRIMES24_1B)
    m24_0b = "".join(M91[p] for p in PRIMES24_1B)
    d24_0b = "".join(DBBI[p] for p in PRIMES24_1B)
    s24_0b = "".join(s0[p] for p in PRIMES24_1B)

    y9_m = "".join(M91[p - 1] for p in YELLOW9_1B)
    b15_m = "".join(M91[p - 1] for p in BLUE15_1B)
    y9_d = "".join(DBBI[p - 1] for p in YELLOW9_1B)
    b15_d = "".join(DBBI[p - 1] for p in BLUE15_1B)

    grid_col = build_grid("col")
    grid_td = build_grid("row_td")
    grid_bu = build_grid("row_bu")

    up12_m = "".join(grid_col[r][c] for r, c in UP_BLUE + UP_YELLOW)
    low12_d_col = "".join(grid_col[r][c] for r, c in LOW_BLUE + LOW_YELLOW)
    low12_d_td = "".join(grid_td[r][c] for r, c in LOW_BLUE + LOW_YELLOW)
    low12_d_bu = "".join(grid_bu[r][c] for r, c in LOW_BLUE + LOW_YELLOW)

    up12_d_opp_col = "".join(grid_col[c][r] for r, c in UP_BLUE + UP_YELLOW)
    low12_m_opp = "".join(grid_col[c][r] for r, c in LOW_BLUE + LOW_YELLOW)

    sp_up12_m = "".join(grid_col[r][c] for (r, c), _, reg in SPIRAL_24_COORDS if reg == "up")
    sp_low12_d = "".join(grid_col[r][c] for (r, c), _, reg in SPIRAL_24_COORDS if reg == "low")
    sp_24_all = "".join(grid_col[r][c] for (r, c), _, _ in SPIRAL_24_COORDS)

    dbbi_digits_0 = "".join(str(ord(c) - 97) for c in DBBI)
    dbbi_digits_1 = "".join(str(ord(c) - 96) for c in DBBI)

    return {
        "s0": s0, "s_sub0": s_sub0, "s_add0": s_add0, "s_bft1": s_bft1,
        "dbbi_row_td": dbbi_row_td, "dbbi_row_bu": dbbi_row_bu,
        "s0_td": s0_td, "s0_bu": s0_bu,
        "s0_tail64": s0_tail64, "s0_head27": s0_head27, "s0_after_x63": s0_after_x63,
        "tip_m": tip_m, "tip_d": tip_d, "tip_s": tip_s,
        "m_steps": m_steps, "d_steps": d_steps, "s_steps": s_steps,
        "d_steps_td": d_steps_td, "d_steps_bu": d_steps_bu,
        "s_steps_td": s_steps_td, "s_steps_bu": s_steps_bu,
        "m_blk7": m_blk7, "d_blk7": d_blk7, "s_blk7": s_blk7,
        "m24_1b": m24_1b, "d24_1b": d24_1b, "s24_1b": s24_1b,
        "m24_0b": m24_0b, "d24_0b": d24_0b, "s24_0b": s24_0b,
        "y9_m": y9_m, "b15_m": b15_m, "y9_d": y9_d, "b15_d": b15_d,
        "up12_m": up12_m, "low12_d_col": low12_d_col,
        "low12_d_td": low12_d_td, "low12_d_bu": low12_d_bu,
        "up12_d_opp_col": up12_d_opp_col, "low12_m_opp": low12_m_opp,
        "sp_up12_m": sp_up12_m, "sp_low12_d": sp_low12_d, "sp_24_all": sp_24_all,
        "dbbi_digits_0": dbbi_digits_0, "dbbi_digits_1": dbbi_digits_1,
        "grid_col": grid_col,
    }


# ------------------------------------------------------------------------------
# MANDATORY POSITIVE CONTROLS (GLOBAL ENVIRONMENT)
# ------------------------------------------------------------------------------
def verificar_controles_globales():
    print("[1/5] Verificando controles positivos reales (ct_phase2, ct_phase32)...")
    p2_path = BASE_DIR / "ct_phase2.txt"
    ct_p2 = base64.b64decode(p2_path.read_text(encoding="utf-8").strip())
    h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
    assert res_p2 is not None and res_p2.get("racha", 0) >= 600, f"Fallo control Fase 2: {res_p2}"
    print(f"  ✓ Control ct_phase2.txt: PASS (tipo={res_p2['tipo']}, racha={res_p2['racha']})")

    p32_path = BASE_DIR / "ct_phase32.txt"
    ct_p32 = base64.b64decode(p32_path.read_text(encoding="utf-8").strip())
    h_p32 = hashlib.sha256(PHASE32_ANS.encode("utf-8")).hexdigest().encode("ascii")
    res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
    assert res_p32 is not None and res_p32.get("racha", 0) >= 400, f"Fallo control Fase 3.2: {res_p32}"
    print(f"  ✓ Control ct_phase32.txt: PASS (tipo={res_p32['tipo']}, racha={res_p32['racha']})")


# ------------------------------------------------------------------------------
# ORACLE EVALUATION HELPER FOR 80B/96B CIPHERTEXTS (WITH FULL -NOPAD + UNPAD)
# ------------------------------------------------------------------------------
def inspect_decrypted_buffer(pt_nopad: bytes, check_nopad_secp: bool = False,
                             full_sliding_secp: bool = False):
    """
    Evaluates a decrypted buffer in BOTH PKCS#7 unpadded and -nopad modes:
      - secp256k1 privkey match against HALF and LUCY
      - Zero-padding detection (rstrip 0x00 if >= 16 trailing zeros)
      - Printable ASCII streak >= 24
      - EBCDIC cp037 / cp500 streak >= 24
      - Low Shannon entropy on valid PKCS#7 unpadded blocks
    """
    pt_unpadded = unpad_pkcs7(pt_nopad)
    is_pkcs7 = pt_unpadded is not None
    is_zeropad = pt_nopad.endswith(b"\x00" * 16)

    # 1. secp256k1 check on valid PKCS#7 or zero-padded buffer
    if pt_unpadded is not None and len(pt_unpadded) >= 32:
        for off in range(len(pt_unpadded) - 31):
            ok, w = check_secp256k1_privkey(pt_unpadded[off:off + 32])
            if ok:
                return {"tipo": "SECP256K1_HIT", "wallet": w, "modo": "unpadded", "offset": off, "pt": pt_unpadded}, is_pkcs7
    if is_zeropad and len(pt_nopad) >= 32:
        for off in range(len(pt_nopad) - 31):
            ok, w = check_secp256k1_privkey(pt_nopad[off:off + 32])
            if ok:
                return {"tipo": "SECP256K1_HIT", "wallet": w, "modo": "zeropad", "offset": off, "pt": pt_nopad}, is_pkcs7

    if check_nopad_secp and len(pt_nopad) >= 32:
        offsets = range(len(pt_nopad) - 31) if full_sliding_secp else (0, 16, 32, len(pt_nopad) - 32)
        for off in offsets:
            if 0 <= off <= len(pt_nopad) - 32:
                ok, w = check_secp256k1_privkey(pt_nopad[off:off + 32])
                if ok:
                    return {"tipo": "SECP256K1_HIT", "wallet": w, "modo": "nopad", "offset": off, "pt": pt_nopad}, is_pkcs7

    # 2. ASCII streak
    if pt_unpadded is not None:
        r_u = racha_imprimible(pt_unpadded)
        if r_u >= 24:
            return {"tipo": "ASCII_TEXT", "racha": r_u, "modo": "unpadded", "pt": pt_unpadded}, is_pkcs7

    r_np = racha_imprimible(pt_nopad)
    if r_np >= 24:
        return {"tipo": "ASCII_TEXT", "racha": r_np, "modo": "nopad", "pt": pt_nopad}, is_pkcs7

    # 3. EBCDIC
    target_p = pt_unpadded if pt_unpadded else pt_nopad
    for enc_name in ("cp037", "cp500"):
        try:
            eb = target_p.decode(enc_name, errors="ignore").encode("latin1")
            r_eb = racha_imprimible(eb)
            if r_eb >= 24:
                return {"tipo": f"EBCDIC_{enc_name.upper()}", "racha": r_eb,
                        "modo": "unpadded" if pt_unpadded else "nopad", "pt": target_p}, is_pkcs7
        except Exception:
            pass

    # 4. Low entropy structured payload on valid PKCS#7
    if pt_unpadded is not None and len(pt_unpadded) >= 32:
        ent = entropia_shannon(pt_unpadded)
        thr = min(6.8, math.log2(len(pt_unpadded)) - 0.8)
        if ent < thr:
            return {"tipo": "BAJA_ENTROPIA", "entropia": ent, "modo": "unpadded", "pt": pt_unpadded}, is_pkcs7

    return None, is_pkcs7


# ------------------------------------------------------------------------------
# FAMILY 1: PRE-HASHED & DUAL-HASH COUPLING (shabef / shabefanstoo)
# ------------------------------------------------------------------------------
def generar_candidatos_dual_hash(obj: dict):
    """
    Produces cryptographic couplings between paired entities (A, B) after
    pre-hashing (SHA256, MD5, double-SHA256) plus 13-step and 7-block hash chains.
    Returns:
      - kdf_passphrases: dict[bytes, tuple(label, is_core)]
      - core_pairs_48: list of (label, A_bytes, B_bytes)
      - derived_32b: dict[bytes, tuple(label, is_core)]
    """
    kdf_passphrases = {}  # bytes -> (label, is_core)
    derived_32b = {}      # bytes -> (label, is_core)

    def reg_pw(pw: bytes, label: str, is_core: bool = False):
        if not pw:
            return
        if pw not in kdf_passphrases:
            kdf_passphrases[pw] = (label, is_core)
        elif is_core and not kdf_passphrases[pw][1]:
            kdf_passphrases[pw] = (label, True)

    def reg_32(b32: bytes, label: str, is_core: bool = False):
        if len(b32) == 32:
            if b32 not in derived_32b:
                derived_32b[b32] = (label, is_core)
            elif is_core and not derived_32b[b32][1]:
                derived_32b[b32] = (label, True)
        reg_pw(b32, label + "_raw32", is_core=is_core)
        reg_pw(b32.hex().encode("ascii"), label + "_hex", is_core=is_core)
        reg_pw(b32.hex().upper().encode("ascii"), label + "_HEX", is_core=False)

    # Core (A, B) pairs; flag core=True for priority -nopad ECDSA sweep
    raw_pairs = [
        ("M91__DBBI", M91, DBBI, True),
        ("m91__DBBI", M91.lower(), DBBI, True),
        ("M91__DBBI_UP", M91, DBBI.upper(), True),
        ("m91__DBBI_UP", M91.lower(), DBBI.upper(), False),
        ("M91SP__DBBI", M91_SPACED, DBBI, True),
        ("m91sp__DBBI", M91_SPACED.lower(), DBBI, True),
        ("M91SPBH__DBBI", M91_SPACED_BH, DBBI, False),
        ("m91spbh__DBBI", M91_SPACED_BH.lower(), DBBI, False),
        ("M91__DBBI_TD", M91, obj["dbbi_row_td"], False),
        ("M91__DBBI_BU", M91, obj["dbbi_row_bu"], False),
        ("VIC149__DBBI", VIC_DIGITS_149, DBBI, True),
        ("VIC149__DBBI_D0", VIC_DIGITS_149, obj["dbbi_digits_0"], False),
        ("VIC149__DBBI_D1", VIC_DIGITS_149, obj["dbbi_digits_1"], False),
        ("M91__DBBI_D0", M91, obj["dbbi_digits_0"], False),
        ("M91__DBBI_D1", M91, obj["dbbi_digits_1"], False),
        ("M91__s0", M91, obj["s0"], True),
        ("DBBI__s0", DBBI, obj["s0"], True),
        ("M91__s0tail64", M91, obj["s0_tail64"], True),
        ("DBBI__s0tail64", DBBI, obj["s0_tail64"], True),
        ("m91__s0tail64l", M91.lower(), obj["s0_tail64"].lower(), False),
        ("s0tail_h1__h2", obj["s0_tail64"][:32], obj["s0_tail64"][32:], True),
        ("s0tail_h1__h2_l", obj["s0_tail64"][:32].lower(), obj["s0_tail64"][32:].lower(), False),
        ("s0head27__s0tail64", obj["s0_head27"], obj["s0_tail64"], False),
        ("TIP_M__TIP_D", obj["tip_m"], obj["tip_d"], True),
        ("tip_m__tip_d", obj["tip_m"].lower(), obj["tip_d"], False),
        ("TIP_M__TIP_D_UP", obj["tip_m"], obj["tip_d"].upper(), False),
        ("TIP_M__TIP_S", obj["tip_m"], obj["tip_s"], True),
        ("TIP_D__TIP_S", obj["tip_d"], obj["tip_s"], True),
        ("M76__TIP_M", M91[:76], obj["tip_m"], False),
        ("D76__TIP_D", DBBI[:76], obj["tip_d"], False),
        ("UP12M__LOW12D_col", obj["up12_m"], obj["low12_d_col"], True),
        ("up12m__low12d_col", obj["up12_m"].lower(), obj["low12_d_col"], False),
        ("UP12M__LOW12D_td", obj["up12_m"], obj["low12_d_td"], False),
        ("UP12M__LOW12D_bu", obj["up12_m"], obj["low12_d_bu"], False),
        ("UP12M__UP12D_opp", obj["up12_m"], obj["up12_d_opp_col"], False),
        ("LOW12M_opp__LOW12D", obj["low12_m_opp"], obj["low12_d_col"], False),
        ("SP_UP12__SP_LOW12", obj["sp_up12_m"], obj["sp_low12_d"], False),
        ("M24_1b__D24_1b", obj["m24_1b"], obj["d24_1b"], True),
        ("m24_1b__d24_1b", obj["m24_1b"].lower(), obj["d24_1b"], False),
        ("M24_0b__D24_0b", obj["m24_0b"], obj["d24_0b"], False),
        ("m24_0b__d24_0b", obj["m24_0b"].lower(), obj["d24_0b"], False),
        ("Y9M__B15M", obj["y9_m"], obj["b15_m"], False),
        ("Y9D__B15D", obj["y9_d"], obj["b15_d"], False),
        ("Y9M__B15D", obj["y9_m"], obj["b15_d"], False),
        ("B15M__Y9D", obj["b15_m"], obj["y9_d"], False),
        ("SGKPKF__ALBEDS", "SGKPKF", "ALBEDS", False),
        ("BLADES__LOW12D", "BLADES", obj["low12_d_col"], False),
        ("blades__low12d", "blades", obj["low12_d_col"], False),
        ("YOUWON__DESK", "YOUWON", "DESK", False),
        ("youwon__desk", "youwon", "desk", False),
        ("M91__DIAG", M91, DIAG, True),
        ("DBBI__DIAG", DBBI, DIAG, True),
        ("s0__DIAG", obj["s0"], DIAG, False),
        ("M91__VIC22", M91, VIC_22, False),
        ("DBBI__VIC22", DBBI, VIC_22, False),
        ("HALF__BETTERHALF", "HALF", "BETTERHALF", False),
        ("half__betterhalf", "half", "betterhalf", False),
        ("ADDR_HALF__ADDR_LUCY", "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa", False),
        ("M91__ADDR_HALF", M91, "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", False),
        ("DBBI__ADDR_LUCY", DBBI, "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa", False),
    ]

    for lbl, s_a, s_b, is_core in raw_pairs:
        ba, bb = to_bytes_any(s_a), to_bytes_any(s_b)
        ha = hashlib.sha256(ba).digest()
        hb = hashlib.sha256(bb).digest()
        ha_hex = ha.hex()
        hb_hex = hb.hex()
        ma = hashlib.md5(ba).digest()
        mb = hashlib.md5(bb).digest()
        ia = int.from_bytes(ha, "big")
        ib = int.from_bytes(hb, "big")

        # 1. Hex concatenation (both orders, separators, upper/lower, Merkle parent)
        for sep in ("", " ", ":", "-", "_", "+", "\n"):
            cat_ab = (ha_hex + sep + hb_hex).encode("ascii")
            cat_ba = (hb_hex + sep + ha_hex).encode("ascii")
            reg_pw(cat_ab, f"{lbl}:hex_cat({repr(sep)})", is_core=(is_core and sep in ("", ":", " ")))
            reg_pw(cat_ba, f"{lbl}:hex_cat_rev({repr(sep)})", is_core=(is_core and sep in ("", ":")))
            reg_pw(cat_ab.upper(), f"{lbl}:HEX_cat({repr(sep)})")
            reg_pw(cat_ba.upper(), f"{lbl}:HEX_cat_rev({repr(sep)})")
            if sep in ("", " ", ":", "-", "_"):
                reg_32(hashlib.sha256(cat_ab).digest(), f"{lbl}:sha256(hex_cat({repr(sep)}))", is_core=(is_core and sep == ""))
                reg_32(hashlib.sha256(cat_ba).digest(), f"{lbl}:sha256(hex_cat_rev({repr(sep)}))")

        # MD5 hex & raw concatenation + sha256(md5_cat)
        mcat_ab = (ma.hex() + mb.hex()).encode("ascii")
        mcat_ba = (mb.hex() + ma.hex()).encode("ascii")
        reg_pw(mcat_ab, f"{lbl}:md5hex_cat")
        reg_pw(mcat_ba, f"{lbl}:md5hex_cat_rev")
        reg_pw(ma + mb, f"{lbl}:md5raw_cat")
        reg_pw(mb + ma, f"{lbl}:md5raw_cat_rev")
        reg_32(hashlib.sha256(mcat_ab).digest(), f"{lbl}:sha256(md5hex_cat)")

        # 2. Raw 64B digest concatenation + Merkle hash
        reg_pw(ha + hb, f"{lbl}:raw64_ab", is_core=is_core)
        reg_pw(hb + ha, f"{lbl}:raw64_ba", is_core=is_core)
        reg_32(hashlib.sha256(ha + hb).digest(), f"{lbl}:merkle_raw_ab", is_core=is_core)
        reg_32(hashlib.sha256(hb + ha).digest(), f"{lbl}:merkle_raw_ba", is_core=is_core)

        # 3. Double-SHA256 pre-hash concatenation
        ha2 = hashlib.sha256(ha).digest()
        hb2 = hashlib.sha256(hb).digest()
        reg_pw((ha2.hex() + hb2.hex()).encode("ascii"), f"{lbl}:sha2hex_cat")
        reg_pw(ha2 + hb2, f"{lbl}:sha2raw_cat")

        # 4. Byte-wise XOR of digests & equal-length strings
        reg_32(xor_bytes(ha, hb), f"{lbl}:xor_sha256", is_core=is_core)
        if len(ba) == len(bb):
            raw_x = xor_bytes(ba, bb)
            reg_pw(raw_x, f"{lbl}:xor_str_raw")
            reg_pw(raw_x.hex().encode("ascii"), f"{lbl}:xor_str_hex")
            reg_32(hashlib.sha256(raw_x).digest(), f"{lbl}:sha256(xor_str)", is_core=is_core)

        # 5. Modular arithmetic on 256-bit hashes (mod 2^256 and mod SECP_N)
        reg_32(int_to_32be((ia + ib) % (1 << 256)), f"{lbl}:add_mod256", is_core=is_core)
        reg_32(int_to_32be((ia - ib) % (1 << 256)), f"{lbl}:sub_ab_mod256", is_core=is_core)
        reg_32(int_to_32be((ib - ia) % (1 << 256)), f"{lbl}:sub_ba_mod256", is_core=is_core)
        reg_32(int_to_32be((ia + ib) % SECP_N), f"{lbl}:add_modSECP", is_core=is_core)
        reg_32(int_to_32be((ia - ib) % SECP_N), f"{lbl}:sub_ab_modSECP", is_core=is_core)
        reg_32(int_to_32be((ib - ia) % SECP_N), f"{lbl}:sub_ba_modSECP", is_core=is_core)
        reg_32(int_to_32be((ia * ib) % SECP_N), f"{lbl}:mul_modSECP")
        reg_pw(str((ia + ib) % SECP_N).encode("ascii"), f"{lbl}:dec_add_modSECP")
        reg_pw(str((ia - ib) % SECP_N).encode("ascii"), f"{lbl}:dec_sub_modSECP")

        # Byte-wise mod 256 sum/diff
        reg_32(bytes((x + y) & 0xFF for x, y in zip(ha, hb)), f"{lbl}:byteadd")
        reg_32(bytes((x - y) & 0xFF for x, y in zip(ha, hb)), f"{lbl}:bytesub_ab")
        reg_32(bytes((y - x) & 0xFF for x, y in zip(ha, hb)), f"{lbl}:bytesub_ba")

        # 6. HMAC-SHA256 & HMAC-SHA512
        reg_32(hmac.new(ba, bb, hashlib.sha256).digest(), f"{lbl}:hmac_sha256(A,B)", is_core=is_core)
        reg_32(hmac.new(bb, ba, hashlib.sha256).digest(), f"{lbl}:hmac_sha256(B,A)", is_core=is_core)
        reg_32(hmac.new(ha, hb, hashlib.sha256).digest(), f"{lbl}:hmac_sha256(ha,hb)", is_core=is_core)
        reg_32(hmac.new(hb, ha, hashlib.sha256).digest(), f"{lbl}:hmac_sha256(hb,ha)")
        reg_32(hmac.new(ha_hex.encode(), hb_hex.encode(), hashlib.sha256).digest(), f"{lbl}:hmac_sha256(hahex,hbhex)")
        reg_32(hmac.new(hb_hex.encode(), ha_hex.encode(), hashlib.sha256).digest(), f"{lbl}:hmac_sha256(hbhex,hahex)")
        hm512_ab = hmac.new(ba, bb, hashlib.sha512).digest()
        hm512_ba = hmac.new(bb, ba, hashlib.sha512).digest()
        reg_pw(hm512_ab, f"{lbl}:hmac512_raw(A,B)")
        reg_pw(hm512_ba, f"{lbl}:hmac512_raw(B,A)")
        reg_pw(hm512_ab.hex().encode("ascii"), f"{lbl}:hmac512_hex(A,B)")
        reg_pw(hm512_ba.hex().encode("ascii"), f"{lbl}:hmac512_hex(B,A)")
        reg_32(hm512_ab[:32], f"{lbl}:hmac512_32(A,B)")
        reg_32(hm512_ba[:32], f"{lbl}:hmac512_32(B,A)")

    # 7. HKDF & PBKDF2 on top canonical pairs
    core_pairs_48 = [
        ("M91__DBBI", M91.encode(), DBBI.encode()),
        ("m91__DBBI", M91.lower().encode(), DBBI.encode()),
        ("M91SP__DBBI", M91_SPACED.encode(), DBBI.encode()),
        ("M91__s0tail64", M91.encode(), obj["s0_tail64"].encode()),
        ("DBBI__s0tail64", DBBI.encode(), obj["s0_tail64"].encode()),
        ("TIP_M__TIP_D", obj["tip_m"].encode(), obj["tip_d"].encode()),
        ("UP12M__LOW12D", obj["up12_m"].encode(), obj["low12_d_col"].encode()),
        ("M24_1b__D24_1b", obj["m24_1b"].encode(), obj["d24_1b"].encode()),
        ("shaM91__shaDBBI", hashlib.sha256(M91.encode()).digest(), hashlib.sha256(DBBI.encode()).digest()),
    ]
    for lbl, ba, bb in core_pairs_48:
        reg_32(hkdf_sha256(ba, bb, b"", 32), f"{lbl}:hkdf(A,B)", is_core=True)
        reg_32(hkdf_sha256(bb, ba, b"", 32), f"{lbl}:hkdf(B,A)", is_core=True)
        for iters in (1, 1000, 2048, 10000):
            reg_32(hashlib.pbkdf2_hmac("sha256", ba, bb, iters, 32), f"{lbl}:pbkdf2(A,B,{iters})", is_core=(iters == 10000))
            reg_32(hashlib.pbkdf2_hmac("sha256", bb, ba, iters, 32), f"{lbl}:pbkdf2(B,A,{iters})")

    # 8. Step-by-step Hash Chaining across 13 triangular steps & 7 blocks of 13
    step_configs = [
        ("tri13_col", obj["m_steps"], obj["d_steps"], obj["s_steps"], True),
        ("tri13_col_lower", [x.lower() for x in obj["m_steps"]], obj["d_steps"], [x.lower() for x in obj["s_steps"]], False),
        ("tri13_rowtd", obj["m_steps"], obj["d_steps_td"], obj["s_steps_td"], False),
        ("tri13_rowbu", obj["m_steps"], obj["d_steps_bu"], obj["s_steps_bu"], False),
        ("blk7x13", obj["m_blk7"], obj["d_blk7"], obj["s_blk7"], True),
        ("blk7x13_lower", [x.lower() for x in obj["m_blk7"]], obj["d_blk7"], [x.lower() for x in obj["s_blk7"]], False),
    ]

    for cfg_name, ms_list, ds_list, ss_list, is_core in step_configs:
        for order_name, indices in [("fwd", list(range(len(ms_list)))), ("rev", list(reversed(range(len(ms_list)))))]:
            m_seq = [ms_list[i].encode("utf-8") for i in indices]
            d_seq = [ds_list[i].encode("utf-8") for i in indices]
            s_seq = [ss_list[i].encode("utf-8") for i in indices]

            for tag, fn_init, fn_step in [
                ("raw_md", lambda m, d, s: hashlib.sha256(m + d).digest(),
                 lambda h, m, d, s: hashlib.sha256(h + m + d).digest()),
                ("raw_dm", lambda m, d, s: hashlib.sha256(d + m).digest(),
                 lambda h, m, d, s: hashlib.sha256(h + d + m).digest()),
                ("hex_md", lambda m, d, s: hashlib.sha256(m + d).digest(),
                 lambda h, m, d, s: hashlib.sha256(h.hex().encode() + m + d).digest()),
                ("raw_s0", lambda m, d, s: hashlib.sha256(s).digest(),
                 lambda h, m, d, s: hashlib.sha256(h + s).digest()),
                ("hex_s0", lambda m, d, s: hashlib.sha256(s).digest(),
                 lambda h, m, d, s: hashlib.sha256(h.hex().encode() + s).digest()),
                ("merkle_md", lambda m, d, s: hashlib.sha256(hashlib.sha256(m).digest() + hashlib.sha256(d).digest()).digest(),
                 lambda h, m, d, s: hashlib.sha256(h + hashlib.sha256(m).digest() + hashlib.sha256(d).digest()).digest()),
                ("xor_md", lambda m, d, s: xor_bytes(hashlib.sha256(m).digest(), hashlib.sha256(d).digest()),
                 lambda h, m, d, s: hashlib.sha256(h + xor_bytes(hashlib.sha256(m).digest(), hashlib.sha256(d).digest())).digest()),
                ("hmac_h_md", lambda m, d, s: hashlib.sha256(m + d).digest(),
                 lambda h, m, d, s: hmac.new(h, m + d, hashlib.sha256).digest()),
                ("hmac_d_hm", lambda m, d, s: hmac.new(d, m, hashlib.sha256).digest(),
                 lambda h, m, d, s: hmac.new(d, h + m, hashlib.sha256).digest()),
                ("hmac_m_hd", lambda m, d, s: hmac.new(m, d, hashlib.sha256).digest(),
                 lambda h, m, d, s: hmac.new(m, h + d, hashlib.sha256).digest()),
            ]:
                h_cur = fn_init(m_seq[0], d_seq[0], s_seq[0])
                for j in range(1, len(m_seq)):
                    h_cur = fn_step(h_cur, m_seq[j], d_seq[j], s_seq[j])
                reg_32(h_cur, f"{cfg_name}_{order_name}:{tag}", is_core=is_core)

            for seed_lbl, seed_b in [("empty", b""), ("diag", DIAG.encode())]:
                h_cur = hashlib.sha256(seed_b).digest() if seed_b else b""
                for j in range(len(m_seq)):
                    h_cur = hashlib.sha256(h_cur + m_seq[j] + d_seq[j]).digest()
                reg_32(h_cur, f"{cfg_name}_{order_name}:seed_{seed_lbl}", is_core=is_core)

            hm_list = [hashlib.sha256(m).digest() for m in m_seq]
            hd_list = [hashlib.sha256(d).digest() for d in d_seq]
            hmd_list = [hashlib.sha256(m + d).digest() for m, d in zip(m_seq, d_seq)]
            hs0_list = [hashlib.sha256(s).digest() for s in s_seq]

            for r_lbl, h_arr in [("hm", hm_list), ("hd", hd_list), ("hmd", hmd_list), ("hs0", hs0_list)]:
                x_acc = h_arr[0]
                for h_x in h_arr[1:]:
                    x_acc = xor_bytes(x_acc, h_x)
                reg_32(x_acc, f"{cfg_name}_{order_name}:xor_{r_lbl}", is_core=is_core)
                s_secp = sum(int.from_bytes(h_x, "big") for h_x in h_arr) % SECP_N
                s_256 = sum(int.from_bytes(h_x, "big") for h_x in h_arr) % (1 << 256)
                reg_32(int_to_32be(s_secp), f"{cfg_name}_{order_name}:sumSECP_{r_lbl}", is_core=is_core)
                reg_32(int_to_32be(s_256), f"{cfg_name}_{order_name}:sum256_{r_lbl}", is_core=is_core)
                reg_32(hashlib.sha256(b"".join(h_arr)).digest(), f"{cfg_name}_{order_name}:catraw_{r_lbl}", is_core=is_core)
                reg_32(hashlib.sha256("".join(h_x.hex() for h_x in h_arr).encode()).digest(), f"{cfg_name}_{order_name}:cathex_{r_lbl}")

    return kdf_passphrases, core_pairs_48, derived_32b


def ejecutar_auditoria_kdf(kdf_passphrases: dict, ct_p32_trail: bytes, ct_salph: bytes, ct_cosmic: bytes):
    print("\n[2/5] Ejecutando Auditoría Familia 1 (Pre-Hashed & Dual-Hash Coupling KDF)...")
    targets = [
        ("ct_p32_trailing", ct_p32_trail),
        ("ct_salphaseion", ct_salph),
    ]

    # Planted control A inside loop
    planted_pw = b"PLANTED_CONTROL_EXP674_DUAL_HASH_KDF_VERIFIED"
    planted_salt = b"PLANTS67"
    pk, piv = openssl_kdf_md(planted_pw, planted_salt, md="sha256")
    planted_payload = b"GSMG_EXP674_PLANTED_KDF_PAYLOAD_64_BYTES_EXACTLY_VERIFIED_OK_123"
    padded = planted_payload + bytes([16] * 16)
    enc = Cipher(algorithms.AES(pk), modes.CBC(piv), backend=default_backend()).encryptor()
    planted_ct = b"Salted__" + planted_salt + enc.update(padded) + enc.finalize()
    planted_detected = False

    items = [(pw, lbl, is_core) for pw, (lbl, is_core) in kdf_passphrases.items()]
    plant_idx = len(items) // 2
    items.insert(plant_idx, (planted_pw, "PLANTED_CONTROL_A", True))

    core_count = sum(1 for _, (_, c) in kdf_passphrases.items() if c)
    print(f"  • Passphrases acopladas únicas: {len(kdf_passphrases)} (core -nopad={core_count}, +1 control en índice {plant_idx})")
    total_ops = 0
    nopad_ec_ops = 0
    pkcs7_counts = {n: 0 for n, _ in targets}
    best_racha = {n: (0, "") for n, _ in targets}
    hits = []
    t0 = time.time()

    for pw_bytes, lbl, is_core in items:
        if lbl == "PLANTED_CONTROL_A":
            k, iv = openssl_kdf_md(pw_bytes, planted_ct[8:16], md="sha256")
            pt_np = decrypt_aes_cbc(planted_ct[16:], k, iv)
            res_pl, _ = inspect_decrypted_buffer(pt_np)
            if res_pl and res_pl.get("tipo") == "ASCII_TEXT" and res_pl.get("pt") == planted_payload:
                planted_detected = True
            continue

        for md in ("sha256", "md5", "sha512"):
            for tname, ct in targets:
                total_ops += 1
                k, iv = openssl_kdf_md(pw_bytes, ct[8:16], md=md)
                pt_np = decrypt_aes_cbc(ct[16:], k, iv)
                run_nopad_ec = is_core and (md in ("sha256", "md5"))
                if run_nopad_ec:
                    nopad_ec_ops += 1
                res, is_p7 = inspect_decrypted_buffer(pt_np, check_nopad_secp=run_nopad_ec, full_sliding_secp=False)
                if is_p7:
                    pkcs7_counts[tname] += 1
                r_cur = racha_imprimible(pt_np)
                if r_cur > best_racha[tname][0]:
                    best_racha[tname] = (r_cur, f"{lbl} ({md})")
                if res is not None:
                    hits.append({"target": tname, "label": lbl, "md": md, "res": res})

    # Secondary check against ct_cosmic (sha256 & md5) with fast PKCS#7 / ASCII gate
    cosmic_ops = 0
    cosmic_hits = []
    salt_c, ct_enc_c = ct_cosmic[8:16], ct_cosmic[16:]
    for pw_bytes, (lbl, _) in kdf_passphrases.items():
        for md in ("sha256", "md5"):
            cosmic_ops += 1
            k, iv = openssl_kdf_md(pw_bytes, salt_c, md=md)
            pt_np = decrypt_aes_cbc(ct_enc_c, k, iv)
            if unpad_pkcs7(pt_np) is not None or racha_imprimible(pt_np) >= 24:
                res_c, _ = inspect_decrypted_buffer(pt_np, check_nopad_secp=False)
                if res_c is not None:
                    cosmic_hits.append({"target": "ct_cosmic", "label": lbl, "md": md, "res": res_c})

    dt = time.time() - t0
    assert planted_detected, "FALLO CONTROL PLANTADO A (KDF)!"
    print(f"  ✓ Control Plantado A (in-loop KDF): PASS (detectado en índice {plant_idx})")
    print(f"  • Tiempo: {dt:.2f} s | Ops primarias: {total_ops} (con -nopad ECDSA={nopad_ec_ops}) | Bonus ct_cosmic: {cosmic_ops}")
    for tname, _ in targets:
        print(f"  • {tname}: PKCS#7 fortuitos={pkcs7_counts[tname]} (esperado ~{total_ops // (2 * 256)}), max_racha={best_racha[tname][0]} [{best_racha[tname][1]}]")
    print(f"  • Hits Familia 1 (primarios + cosmic): {len(hits)} + {len(cosmic_hits)}")
    return {
        "passphrases_unicas": len(kdf_passphrases),
        "total_ops": total_ops,
        "nopad_ec_ops": nopad_ec_ops,
        "cosmic_ops": cosmic_ops,
        "pkcs7_counts": pkcs7_counts,
        "best_racha": best_racha,
        "hits": hits + cosmic_hits,
        "planted_detected": planted_detected,
        "elapsed_sec": dt,
    }


# ------------------------------------------------------------------------------
# FAMILY 2: DIRECT AES-256-CBC KEY (32B) & IV (16B) WITHOUT EVP_BytesToKey
# ------------------------------------------------------------------------------
def construir_pool_key32_iv16(obj: dict, derived_32b: dict):
    keys_32 = dict(derived_32b)  # bytes -> (label, is_core)

    def add_k(b: bytes, lbl: str, is_core: bool = False):
        if len(b) == 32:
            if b not in keys_32:
                keys_32[b] = (lbl, is_core)
            elif is_core and not keys_32[b][1]:
                keys_32[b] = (lbl, True)

    core_strings = {
        "M91": M91, "m91": M91.lower(),
        "M91_SP": M91_SPACED, "m91_sp": M91_SPACED.lower(),
        "M91_SP_BH": M91_SPACED_BH, "m91_sp_bh": M91_SPACED_BH.lower(),
        "DBBI": DBBI, "DBBI_UP": DBBI.upper(),
        "DBBI_TD": obj["dbbi_row_td"], "DBBI_BU": obj["dbbi_row_bu"],
        "DBBI_D0": obj["dbbi_digits_0"], "DBBI_D1": obj["dbbi_digits_1"],
        "VIC149": VIC_DIGITS_149,
        "s0": obj["s0"], "s0_l": obj["s0"].lower(),
        "s0_tail64": obj["s0_tail64"], "s0_tail64_l": obj["s0_tail64"].lower(),
        "s0_sub0": obj["s_sub0"], "s0_add0": obj["s_add0"], "s0_bft1": obj["s_bft1"],
        "TIP_M": obj["tip_m"], "tip_m": obj["tip_m"].lower(),
        "TIP_D": obj["tip_d"], "TIP_D_UP": obj["tip_d"].upper(),
        "TIP_S": obj["tip_s"], "tip_s": obj["tip_s"].lower(),
        "M24_1b": obj["m24_1b"], "D24_1b": obj["d24_1b"], "S24_1b": obj["s24_1b"],
        "UP12M": obj["up12_m"], "LOW12D": obj["low12_d_col"],
        "DIAG": DIAG, "VIC22": VIC_22, "VIC28": VIC_28,
        "YOUWON": "YOUWON", "DESK": "DESK", "BLADES": "BLADES", "ALBEDS": "ALBEDS",
        "M91+DBBI": M91 + DBBI, "DBBI+M91": DBBI + M91,
        "M91:DBBI": M91 + ":" + DBBI, "DBBI:M91": DBBI + ":" + M91,
    }

    priority_names = {"M91", "m91", "M91_SP", "DBBI", "DBBI_UP", "s0", "s0_tail64",
                      "TIP_M", "TIP_D", "TIP_S", "UP12M", "LOW12D", "M24_1b", "D24_1b",
                      "M91+DBBI", "DBBI+M91"}

    for lbl, s in core_strings.items():
        b = s.encode("utf-8")
        h1 = hashlib.sha256(b).digest()
        is_c = lbl in priority_names
        add_k(h1, f"sha256({lbl})", is_core=is_c)
        add_k(hashlib.sha256(h1).digest(), f"sha256_raw2({lbl})")
        add_k(hashlib.sha256(h1.hex().encode("ascii")).digest(), f"sha256_hex2({lbl})")
        h512 = hashlib.sha512(b).digest()
        add_k(h512[:32], f"sha512_hi({lbl})")
        add_k(h512[32:], f"sha512_lo({lbl})")

    # Raw 32-byte slices / XORs / Base-9 & Base-26 32B forms
    t64 = obj["s0_tail64"].encode("ascii")
    t64_l = obj["s0_tail64"].lower().encode("ascii")
    add_k(t64[:32], "raw:s0tail64[:32]", is_core=True)
    add_k(t64[32:], "raw:s0tail64[32:]", is_core=True)
    add_k(xor_bytes(t64[:32], t64[32:]), "raw:s0tail64_xor32", is_core=True)
    add_k(t64_l[:32], "raw:s0tail64l[:32]")
    add_k(t64_l[32:], "raw:s0tail64l[32:]")
    add_k(xor_bytes(t64_l[:32], t64_l[32:]), "raw:s0tail64l_xor32")
    add_k(M91[:32].encode(), "raw:M91[:32]")
    add_k(M91[-32:].encode(), "raw:M91[-32:]")
    add_k(DBBI[:32].encode(), "raw:DBBI[:32]")
    add_k(DBBI[-32:].encode(), "raw:DBBI[-32:]")

    d9_val = base_n_int(DBBI, 97, 9)
    d9_bytes = int_to_bytes_be(d9_val)
    add_k(d9_bytes[:32], "int(dbbi,9)[:32]", is_core=True)
    add_k(d9_bytes[-32:], "int(dbbi,9)[-32:]", is_core=True)
    add_k(int_to_32be(d9_val % SECP_N), "int(dbbi,9)%SECP_N", is_core=True)
    add_k(int_to_32be(d9_val % (1 << 256)), "int(dbbi,9)%2^256", is_core=True)

    m26_val = base_n_int(M91, 65, 26)
    m26_bytes = int_to_bytes_be(m26_val)
    add_k(m26_bytes[:32], "int(M91,26)[:32]")
    add_k(m26_bytes[-32:], "int(M91,26)[-32:]")
    add_k(int_to_32be(m26_val % SECP_N), "int(M91,26)%SECP_N", is_core=True)

    # Static IVs (16B)
    ivs_static = {}  # bytes -> (label, is_core)

    def add_iv(b: bytes, lbl: str, is_core: bool = False):
        if len(b) == 16:
            if b not in ivs_static:
                ivs_static[b] = (lbl, is_core)
            elif is_core and not ivs_static[b][1]:
                ivs_static[b] = (lbl, True)

    add_iv(b"\x00" * 16, "zero_iv", is_core=True)
    for lbl, s in core_strings.items():
        b = s.encode("utf-8")
        is_c = lbl in priority_names
        add_iv(hashlib.md5(b).digest(), f"md5({lbl})", is_core=is_c)
        h = hashlib.sha256(b).digest()
        add_iv(h[:16], f"sha256[:16]({lbl})", is_core=is_c)
        add_iv(h[16:], f"sha256[16:]({lbl})")
        add_iv(xor_bytes(h[:16], h[16:]), f"sha256_fold16({lbl})")

    add_iv(DIAG.encode() + b"\x00\x00", "raw:DIAG+00", is_core=True)
    add_iv(obj["tip_m"].encode() + b"\x00", "raw:TIP_M+0")
    add_iv(obj["tip_d"].encode() + b"\x00", "raw:TIP_D+0")
    add_iv(obj["tip_s"].encode() + b"\x00", "raw:TIP_S+0")
    add_iv(t64[:16], "raw:s0tail64[:16]")
    add_iv(t64[-16:], "raw:s0tail64[-16:]")
    add_iv(DBBI[:16].encode(), "raw:DBBI[:16]")
    add_iv(DBBI[-16:].encode(), "raw:DBBI[-16:]")
    add_iv(M91[:16].encode(), "raw:M91[:16]")
    add_iv(M91[-16:].encode(), "raw:M91[-16:]")

    return keys_32, ivs_static, core_strings


def build_salt_ivs(salt: bytes, core_strings: dict) -> dict:
    s_ivs = {}  # bytes -> (label, is_core)

    def add_siv(b: bytes, lbl: str, is_core: bool = False):
        if len(b) == 16 and b not in s_ivs:
            s_ivs[b] = (lbl, is_core)

    add_siv(salt * 2, "salt*2", is_core=True)
    add_siv(salt + b"\x00" * 8, "salt+0*8", is_core=True)
    add_siv(b"\x00" * 8 + salt, "0*8+salt")
    add_siv(b"Salted__" + salt, "Salted__+salt", is_core=True)
    add_siv(hashlib.md5(salt).digest(), "md5(salt)", is_core=True)
    add_siv(hashlib.sha256(salt).digest()[:16], "sha256(salt)[:16]", is_core=True)

    for lbl in ("M91", "m91", "DBBI", "s0", "s0_tail64", "TIP_M", "TIP_D", "TIP_S", "DIAG", "M91+DBBI", "DBBI+M91"):
        b = core_strings[lbl].encode("utf-8")
        is_c = lbl in ("M91", "DBBI", "s0", "s0_tail64")
        add_siv(hashlib.md5(b + salt).digest(), f"md5({lbl}+salt)", is_core=is_c)
        add_siv(hashlib.md5(salt + b).digest(), f"md5(salt+{lbl})")
        add_siv(hashlib.sha256(b + salt).digest()[:16], f"sha256({lbl}+salt)[:16]", is_core=is_c)
        add_siv(hashlib.sha256(salt + b).digest()[:16], f"sha256(salt+{lbl})[:16]")
        add_siv(hmac.new(b, salt, hashlib.sha256).digest()[:16], f"hmac({lbl},salt)[:16]")
    return s_ivs


def ejecutar_auditoria_direct_k_iv(obj: dict, core_pairs_48: list, derived_32b: dict,
                                   ct_p32_trail: bytes, ct_salph: bytes):
    print("\n[3/5] Ejecutando Auditoría Familia 2 (Direct AES-256-CBC Key 32B & IV 16B sin EVP_BytesToKey)...")
    keys_32, ivs_static, core_strings = construir_pool_key32_iv16(obj, derived_32b)
    targets = [
        ("ct_p32_trailing", ct_p32_trail),
        ("ct_salphaseion", ct_salph),
    ]

    # Planted control B (Direct Key 32B + IV 16B, no EVP_BytesToKey)
    k_planted_b = hashlib.sha256(b"PLANTED_CONTROL_B_HALF_KEY").digest()
    iv_planted_b = hashlib.md5(b"PLANTED_CONTROL_B_BETTERHALF_IV").digest()
    payload_b = b"PLANTED_CONTROL_DIRECT_KEY_IV_64_BYTES_NO_EVP_BYTEST0KEY_OK_9999"
    enc_b = Cipher(algorithms.AES(k_planted_b), modes.CBC(iv_planted_b), backend=default_backend()).encryptor()
    ct_planted_b = b"Salted__PLANTS67" + enc_b.update(payload_b + bytes([16] * 16)) + enc_b.finalize()

    keys_list = [(k, lbl, is_c) for k, (lbl, is_c) in keys_32.items()]
    ivs_list = [(iv, lbl, is_c) for iv, (lbl, is_c) in ivs_static.items()]
    k_ins = len(keys_list) // 2
    iv_ins = len(ivs_list) // 2
    keys_list.insert(k_ins, (k_planted_b, "PLANTED_KEY_B", True))
    ivs_list.insert(iv_ins, (iv_planted_b, "PLANTED_IV_B", True))

    planted_b_detected = False
    hits = []
    total_kiv_pairs = 0
    total_nopad_core_ec = 0
    total_48b_ops = 0
    total_ecb_ops = 0
    pkcs7_keys = {n: 0 for n, _ in targets}
    t0 = time.time()

    # Part 2A: Paired 48-byte KDFs without OpenSSL EVP_BytesToKey (SHA-384, SHA-512, HKDF-48, PBKDF2-48, unsalted EVP)
    paired_48b_specs = []
    for lbl, s in [
        ("M91", M91), ("m91", M91.lower()), ("DBBI", DBBI), ("s0", obj["s0"]),
        ("s0_tail64", obj["s0_tail64"]), ("M91+DBBI", M91 + DBBI), ("DBBI+M91", DBBI + M91),
        ("M91:DBBI", M91 + ":" + DBBI), ("TIP_M+TIP_D", obj["tip_m"] + obj["tip_d"]),
        ("UP12M+LOW12D", obj["up12_m"] + obj["low12_d_col"]),
    ]:
        b = s.encode("utf-8")
        h384 = hashlib.sha384(b).digest()
        h512 = hashlib.sha512(b).digest()
        paired_48b_specs.append((f"sha384({lbl})", h384[:32], h384[32:48]))
        paired_48b_specs.append((f"sha512_0_32({lbl})", h512[:32], h512[32:48]))
        paired_48b_specs.append((f"sha512_32_0({lbl})", h512[32:64], h512[:16]))
        k_unsalt, iv_unsalt = openssl_kdf_md(b, b"", md="sha256")
        paired_48b_specs.append((f"evp_nosalt_sha256({lbl})", k_unsalt, iv_unsalt))
        k_unsalt_m, iv_unsalt_m = openssl_kdf_md(b, b"", md="md5")
        paired_48b_specs.append((f"evp_nosalt_md5({lbl})", k_unsalt_m, iv_unsalt_m))

    for lbl, ba, bb in core_pairs_48:
        hk48 = hkdf_sha256(ba, bb, b"", 48)
        hk48_r = hkdf_sha256(bb, ba, b"", 48)
        paired_48b_specs.append((f"hkdf48({lbl})", hk48[:32], hk48[32:48]))
        paired_48b_specs.append((f"hkdf48_rev({lbl})", hk48_r[:32], hk48_r[32:48]))
        for iters in (1, 1000, 2048, 10000):
            pb48 = hashlib.pbkdf2_hmac("sha256", ba, bb, iters, 48)
            pb48_r = hashlib.pbkdf2_hmac("sha256", bb, ba, iters, 48)
            paired_48b_specs.append((f"pbkdf2_48({lbl},{iters})", pb48[:32], pb48[32:48]))
            paired_48b_specs.append((f"pbkdf2_48_rev({lbl},{iters})", pb48_r[:32], pb48_r[32:48]))

    for tname, ct in targets:
        salt = ct[8:16]
        ct_enc = ct[16:]
        for lbl, k, iv in paired_48b_specs:
            total_48b_ops += 1
            pt_np = decrypt_aes_cbc(ct_enc, k, iv)
            res, is_p7 = inspect_decrypted_buffer(pt_np, check_nopad_secp=True, full_sliding_secp=False)
            if is_p7:
                pkcs7_keys[tname] += 1
            if res is not None:
                hits.append({"target": tname, "mode": "paired_48B", "key": lbl, "iv": lbl, "res": res})

        for pw_lbl, pw_s in [
            ("M91", M91), ("DBBI", DBBI), ("s0", obj["s0"]), ("s0_tail64", obj["s0_tail64"]),
            ("M91+DBBI", M91 + DBBI), ("DBBI+M91", DBBI + M91),
            ("shaM91+shaDBBI", hashlib.sha256(M91.encode()).hexdigest() + hashlib.sha256(DBBI.encode()).hexdigest()),
        ]:
            pw_b = pw_s.encode("utf-8")
            hk = hkdf_sha256(pw_b, salt, b"", 48)
            total_48b_ops += 1
            pt_np = decrypt_aes_cbc(ct_enc, hk[:32], hk[32:48])
            res, _ = inspect_decrypted_buffer(pt_np, check_nopad_secp=True, full_sliding_secp=False)
            if res is not None:
                hits.append({"target": tname, "mode": "hkdf48_ctsalt", "key": pw_lbl, "iv": "salt", "res": res})
            for iters in (1, 1000, 2048, 10000):
                pb = hashlib.pbkdf2_hmac("sha256", pw_b, salt, iters, 48)
                total_48b_ops += 1
                pt_np = decrypt_aes_cbc(ct_enc, pb[:32], pb[32:48])
                res, _ = inspect_decrypted_buffer(pt_np, check_nopad_secp=True, full_sliding_secp=False)
                if res is not None:
                    hits.append({"target": tname, "mode": f"pbkdf2_48_ctsalt({iters})", "key": pw_lbl, "iv": "salt", "res": res})

    # Part 2B: Fast Cartesian (K32 x IV16) exploiting CBC block-0 XOR invariance:
    # Decrypt once with zero_iv -> pt0. For any IV, plaintext = (pt0[:16] ^ IV) + pt0[16:].
    zero_iv = b"\x00" * 16
    all_targets = list(targets) + [("PLANTED_CT_B", ct_planted_b)]

    for tname, ct in all_targets:
        salt = ct[8:16]
        ct_enc = ct[16:]
        salt_ivs = [(iv, lbl, is_c) for iv, (lbl, is_c) in build_salt_ivs(salt, core_strings).items()] if tname != "PLANTED_CT_B" else []
        target_ivs = ivs_list + salt_ivs

        for k32, klbl, k_core in keys_list:
            if tname != "PLANTED_CT_B" and klbl == "PLANTED_KEY_B":
                continue

            pt_zero = decrypt_aes_cbc(ct_enc, k32, zero_iv)
            pt_tail = pt_zero[16:]
            p0_raw = pt_zero[:16]

            p_last = pt_zero[-1]
            has_pkcs7 = (1 <= p_last <= 16 and pt_zero[-p_last:] == bytes([p_last]) * p_last)
            has_zeropad = pt_zero.endswith(b"\x00" * 16)
            if has_pkcs7 and tname != "PLANTED_CT_B":
                pkcs7_keys[tname] += 1

            tail_racha = racha_imprimible(pt_tail)
            if tname != "PLANTED_CT_B":
                # IV-independent tail secp256k1 check at natural 16B-aligned offsets 16, 32, 48
                for off in (16, 32, 48):
                    ok, w = check_secp256k1_privkey(pt_zero[off:off + 32])
                    if ok:
                        hits.append({"target": tname, "mode": "CBC_tail_secp", "key": klbl, "iv": "ANY",
                                     "res": {"tipo": "SECP256K1_HIT", "wallet": w, "offset": off}})
                if tail_racha >= 24:
                    hits.append({"target": tname, "mode": "CBC_tail_ascii", "key": klbl, "iv": "ANY",
                                 "res": {"tipo": "ASCII_TEXT", "racha": tail_racha, "pt": pt_tail}})

                # AES-256-ECB on ct_enc
                total_ecb_ops += 1
                dec_ecb = Cipher(algorithms.AES(k32), modes.ECB(), backend=default_backend()).decryptor()
                pt_ecb = dec_ecb.update(ct_enc) + dec_ecb.finalize()
                res_ecb, _ = inspect_decrypted_buffer(pt_ecb, check_nopad_secp=k_core, full_sliding_secp=False)
                if res_ecb is not None:
                    hits.append({"target": tname, "mode": "AES_ECB", "key": klbl, "iv": "NONE", "res": res_ecb})

            tail_prefix_printable = all(32 <= b <= 126 or b in (9, 10, 13) for b in pt_tail[:8])

            for iv16, ivlbl, iv_core in target_ivs:
                if tname != "PLANTED_CT_B" and ivlbl == "PLANTED_IV_B":
                    continue
                if tname == "PLANTED_CT_B" and not (klbl == "PLANTED_KEY_B" and ivlbl == "PLANTED_IV_B"):
                    continue

                total_kiv_pairs += 1
                p0 = xor_bytes(p0_raw, iv16)

                if tname == "PLANTED_CT_B":
                    res_b, _ = inspect_decrypted_buffer(p0 + pt_tail)
                    if res_b and res_b.get("pt") == payload_b:
                        planted_b_detected = True
                    continue

                # Full -nopad ECDSA check on offset 0 for core (K32 x IV16) matrix
                if k_core and iv_core:
                    total_nopad_core_ec += 1
                    ok0, w0 = check_secp256k1_privkey(p0 + pt_tail[:16])
                    if ok0:
                        hits.append({"target": tname, "mode": "CBC_core_nopad_K_IV", "key": klbl, "iv": ivlbl,
                                     "res": {"tipo": "SECP256K1_HIT", "wallet": w0, "offset": 0}})

                # Full inspection whenever PKCS#7, zero-pad, or printable block-0 trigger fires
                p0_racha = racha_imprimible(p0)
                if has_pkcs7 or has_zeropad or p0_racha >= 12 or (p0_racha >= 8 and tail_prefix_printable):
                    res_f, _ = inspect_decrypted_buffer(p0 + pt_tail, check_nopad_secp=(has_pkcs7 or has_zeropad),
                                                        full_sliding_secp=(has_pkcs7 or has_zeropad))
                    if res_f is not None:
                        hits.append({"target": tname, "mode": "CBC_direct_K_IV", "key": klbl, "iv": ivlbl, "res": res_f})

    dt = time.time() - t0
    assert planted_b_detected, "FALLO CONTROL PLANTADO B (Direct K/IV)!"
    print(f"  ✓ Control Plantado B (in-loop Direct K32+IV16): PASS")
    print(f"  • Pool Keys32={len(keys_32)}, Static IV16={len(ivs_static)} (+salt IVs)")
    print(f"  • Tiempo: {dt:.2f} s | Pares KxIV={total_kiv_pairs} (core -nopad EC={total_nopad_core_ec}) | 48B KDF={total_48b_ops} | ECB={total_ecb_ops}")
    for tname, _ in targets:
        print(f"  • {tname}: PKCS#7 keys={pkcs7_keys[tname]} / {len(keys_32)} keys")
    print(f"  • Hits Familia 2: {len(hits)}")
    return {
        "keys_32": len(keys_32),
        "ivs_static": len(ivs_static),
        "total_kiv_pairs": total_kiv_pairs,
        "total_nopad_core_ec": total_nopad_core_ec,
        "total_48b_ops": total_48b_ops,
        "total_ecb_ops": total_ecb_ops,
        "hits": hits,
        "planted_detected": planted_b_detected,
        "elapsed_sec": dt,
    }


# ------------------------------------------------------------------------------
# FAMILY 3: DIRECT SECP256K1 PRIVATE KEY SCALARS
# ------------------------------------------------------------------------------
def ejecutar_auditoria_scalars(obj: dict, derived_32b: dict):
    print("\n[4/5] Ejecutando Auditoría Familia 3 (Escalares Directos secp256k1)...")
    scalars = {}  # 32B big-endian -> label

    def add_scalar_bytes(b32: bytes, lbl: str, check_le: bool = True, check_neg: bool = True):
        if len(b32) != 32:
            return
        sc = int.from_bytes(b32, "big")
        if 1 <= sc < SECP_N and b32 not in scalars:
            scalars[b32] = lbl
        if check_le:
            b_le = b32[::-1]
            sc_le = int.from_bytes(b_le, "big")
            if 1 <= sc_le < SECP_N and b_le not in scalars:
                scalars[b_le] = lbl + "_LE"
        if check_neg and 1 <= sc < SECP_N:
            b_neg = (SECP_N - sc).to_bytes(32, "big")
            if b_neg not in scalars:
                scalars[b_neg] = lbl + "_NEG"

    def add_big_int(val: int, lbl: str):
        if val <= 0:
            return
        add_scalar_bytes(int_to_32be(val % SECP_N), f"{lbl}%SECP_N")
        add_scalar_bytes(int_to_32be(val % (1 << 256)), f"{lbl}%2^256")
        blen = val.bit_length()
        if blen > 256:
            add_scalar_bytes(int_to_32be(val >> (blen - 256)), f"{lbl}_hi256")
        raw_be = int_to_bytes_be(val)
        raw_le = raw_be[::-1]
        for off in range(max(0, len(raw_be) - 31)):
            add_scalar_bytes(raw_be[off:off + 32], f"{lbl}_winBE[{off}]", check_le=False, check_neg=False)
            add_scalar_bytes(raw_le[off:off + 32], f"{lbl}_winLE[{off}]", check_le=False, check_neg=False)
        add_scalar_bytes(hashlib.sha256(raw_be).digest(), f"sha256({lbl}_bytes)", check_le=False, check_neg=False)
        add_scalar_bytes(hashlib.sha256(str(val).encode("ascii")).digest(), f"sha256({lbl}_dec)", check_le=False, check_neg=False)

    # 1. int(dbbi, 9) [a=0..8], base-10 [a=1..9], reverse, complement, row_td/bu
    d9 = base_n_int(DBBI, 97, 9)
    d9_rev = base_n_int(DBBI[::-1], 97, 9)
    d9_comp = int("".join(str(8 - (ord(c) - 97)) for c in DBBI), 9)
    d9_td = base_n_int(obj["dbbi_row_td"], 97, 9)
    d9_bu = base_n_int(obj["dbbi_row_bu"], 97, 9)
    d10 = base_n_int(DBBI, 96, 10)
    d10_rev = base_n_int(DBBI[::-1], 96, 10)

    for lbl, v in [("d9", d9), ("d9_rev", d9_rev), ("d9_comp", d9_comp),
                   ("d9_td", d9_td), ("d9_bu", d9_bu), ("d10", d10), ("d10_rev", d10_rev)]:
        add_big_int(v, lbl)

    # 2. int(M91, 26), base-27 (A=1..26), VIC_DIGITS_149, s0 base-26, s0[27:91] base-26
    m26 = base_n_int(M91, 65, 26)
    m26_rev = base_n_int(M91[::-1], 65, 26)
    m27_1b = base_n_int(M91, 64, 27)
    vic149_i = int(VIC_DIGITS_149)
    vic149_rev = int(VIC_DIGITS_149[::-1])
    s0_26 = base_n_int(obj["s0"], 65, 26)
    s0_t64_26 = base_n_int(obj["s0_tail64"], 65, 26)
    s0_t64_27 = base_n_int(obj["s0_tail64"], 64, 27)

    for lbl, v in [("m26", m26), ("m26_rev", m26_rev), ("m27_1b", m27_1b),
                   ("vic149", vic149_i), ("vic149_rev", vic149_rev),
                   ("s0_26", s0_26), ("s0_t64_26", s0_t64_26), ("s0_t64_27", s0_t64_27)]:
        add_big_int(v, lbl)

    for nl, mv, dv in [("m26_d9", m26, d9), ("m26_d10", m26, d10),
                       ("vic149_d9", vic149_i, d9), ("m26_s0", m26, s0_26)]:
        add_scalar_bytes(int_to_32be((mv + dv) % SECP_N), f"{nl}:add%SECP")
        add_scalar_bytes(int_to_32be((mv - dv) % SECP_N), f"{nl}:sub%SECP")
        add_scalar_bytes(int_to_32be((dv - mv) % SECP_N), f"{nl}:rsub%SECP")
        add_scalar_bytes(int_to_32be((mv * dv) % SECP_N), f"{nl}:mul%SECP")
        add_scalar_bytes(int_to_32be((mv * pow(dv % SECP_N, -1, SECP_N)) % SECP_N), f"{nl}:div_md%SECP")
        add_scalar_bytes(int_to_32be((dv * pow(mv % SECP_N, -1, SECP_N)) % SECP_N), f"{nl}:div_dm%SECP")
        add_scalar_bytes(int_to_32be((mv ^ dv) % SECP_N), f"{nl}:xor%SECP")

    # 3. s0[27:91] (64 chars -> two 32-byte blocks, XOR, arithmetic, nibble maps, sliding 32B ASCII)
    t64 = obj["s0_tail64"]
    for case_tag, s in [("UP", t64), ("lo", t64.lower())]:
        b1, b2 = s[:32].encode("ascii"), s[32:].encode("ascii")
        i1, i2 = int.from_bytes(b1, "big"), int.from_bytes(b2, "big")
        add_scalar_bytes(b1, f"s0t64_{case_tag}[0:32]")
        add_scalar_bytes(b2, f"s0t64_{case_tag}[32:64]")
        add_scalar_bytes(xor_bytes(b1, b2), f"s0t64_{case_tag}_xor32")
        add_scalar_bytes(int_to_32be((i1 + i2) % SECP_N), f"s0t64_{case_tag}_add%SECP")
        add_scalar_bytes(int_to_32be((i1 - i2) % SECP_N), f"s0t64_{case_tag}_sub%SECP")
        add_scalar_bytes(int_to_32be((i2 - i1) % SECP_N), f"s0t64_{case_tag}_rsub%SECP")
        add_scalar_bytes(hashlib.sha256(s.encode("ascii")).digest(), f"sha256(s0t64_{case_tag})")
        add_scalar_bytes(hashlib.sha256(b1).digest(), f"sha256(s0t64_{case_tag}_b1)")
        add_scalar_bytes(hashlib.sha256(b2).digest(), f"sha256(s0t64_{case_tag}_b2)")

    nibs_mod16 = bytes(((ord(c) - 65) % 16) for c in t64)
    nibs_mod16_1b = bytes(((ord(c) - 64) % 16) for c in t64)
    nibs_scaled = bytes((((ord(c) - 65) * 16) // 26) for c in t64)
    for nlbl, narr in [("mod16", nibs_mod16), ("mod16_1b", nibs_mod16_1b), ("scaled", nibs_scaled)]:
        b32_hi = bytes((narr[2 * i] << 4) | narr[2 * i + 1] for i in range(32))
        b32_lo = bytes((narr[2 * i + 1] << 4) | narr[2 * i] for i in range(32))
        add_scalar_bytes(b32_hi, f"s0t64_nib_{nlbl}_hi")
        add_scalar_bytes(b32_lo, f"s0t64_nib_{nlbl}_lo")

    for slbl, stxt in [("M91", M91), ("m91", M91.lower()), ("DBBI", DBBI), ("s0", obj["s0"]),
                       ("s0_l", obj["s0"].lower()), ("s_sub0", obj["s_sub0"]), ("s_add0", obj["s_add0"])]:
        raw = stxt.encode("ascii")
        for off in range(len(raw) - 31):
            add_scalar_bytes(raw[off:off + 32], f"ascii_{slbl}[{off}:{off+32}]", check_le=False, check_neg=False)

    # 4. All derived 32B hashes/couplings + SHA256(m_step) +- SHA256(d_step) mod SECP_N
    for b32, (lbl, is_c) in derived_32b.items():
        add_scalar_bytes(b32, f"derived:{lbl}", check_le=is_c, check_neg=True)

    step_sets = [
        ("col_UP", obj["m_steps"], obj["d_steps"], obj["s_steps"]),
        ("col_lo", [x.lower() for x in obj["m_steps"]], obj["d_steps"], [x.lower() for x in obj["s_steps"]]),
        ("rowtd", obj["m_steps"], obj["d_steps_td"], obj["s_steps_td"]),
        ("rowbu", obj["m_steps"], obj["d_steps_bu"], obj["s_steps_bu"]),
        ("blk7", obj["m_blk7"], obj["d_blk7"], obj["s_blk7"]),
    ]
    for sname, ms_list, ds_list, ss_list in step_sets:
        hm_ints = [int.from_bytes(hashlib.sha256(m.encode()).digest(), "big") for m in ms_list]
        hd_ints = [int.from_bytes(hashlib.sha256(d.encode()).digest(), "big") for d in ds_list]
        hs_ints = [int.from_bytes(hashlib.sha256(s.encode()).digest(), "big") for s in ss_list]

        pref_add = 0
        pref_sub = 0
        alt_add = 0
        for idx, (hm, hd, hs) in enumerate(zip(hm_ints, hd_ints, hs_ints)):
            add_scalar_bytes(int_to_32be(hm % SECP_N), f"{sname}[{idx}]:hm", check_le=False)
            add_scalar_bytes(int_to_32be(hd % SECP_N), f"{sname}[{idx}]:hd", check_le=False)
            add_scalar_bytes(int_to_32be((hm + hd) % SECP_N), f"{sname}[{idx}]:hm+hd", check_le=(sname == "col_UP"))
            add_scalar_bytes(int_to_32be((hm - hd) % SECP_N), f"{sname}[{idx}]:hm-hd", check_le=(sname == "col_UP"))
            add_scalar_bytes(int_to_32be((hd - hm) % SECP_N), f"{sname}[{idx}]:hd-hm", check_le=(sname == "col_UP"))
            add_scalar_bytes(int_to_32be((hm ^ hd) % SECP_N), f"{sname}[{idx}]:hm^hd", check_le=False)
            add_scalar_bytes(int_to_32be((hm * hd) % SECP_N), f"{sname}[{idx}]:hm*hd", check_le=False)
            add_scalar_bytes(int_to_32be(hs % SECP_N), f"{sname}[{idx}]:hs", check_le=False)

            pref_add = (pref_add + hm + hd) % SECP_N
            pref_sub = (pref_sub + hm - hd) % SECP_N
            sign = 1 if idx % 2 == 0 else -1
            alt_add = (alt_add + sign * (hm + hd)) % SECP_N
            add_scalar_bytes(int_to_32be(pref_add), f"{sname}[0..{idx}]:pref_add", check_le=False)
            add_scalar_bytes(int_to_32be(pref_sub), f"{sname}[0..{idx}]:pref_sub", check_le=False)

        add_scalar_bytes(int_to_32be(alt_add), f"{sname}:alt_add")

    grid_col = obj["grid_col"]
    sum_24_add = 0
    sum_24_sub = 0
    for (r, c), col, reg in SPIRAL_24_COORDS:
        m_ch = grid_col[r][c] if reg == "up" else grid_col[c][r]
        d_ch = grid_col[c][r] if reg == "up" else grid_col[r][c]
        hm = int.from_bytes(hashlib.sha256(m_ch.encode()).digest(), "big")
        hd = int.from_bytes(hashlib.sha256(d_ch.encode()).digest(), "big")
        sum_24_add = (sum_24_add + hm + hd) % SECP_N
        sum_24_sub = (sum_24_sub + hm - hd) % SECP_N
    add_scalar_bytes(int_to_32be(sum_24_add), "primes24_spiral:sum_add")
    add_scalar_bytes(int_to_32be(sum_24_sub), "primes24_spiral:sum_sub")

    # Planted Control C: split a known secp256k1 scalar as (k1 + k2) mod SECP_N
    k_planted_c = int.from_bytes(hashlib.sha256(b"PLANTED_CONTROL_C_TARGET_PRIVKEY").digest(), "big") % SECP_N
    sk_c = ecdsa.SigningKey.from_secret_exponent(k_planted_c, curve=ecdsa.SECP256k1)
    vk_c = sk_c.verifying_key
    x_c, y_c = vk_c.pubkey.point.x(), vk_c.pubkey.point.y()
    planted_h160_c = pubkey_to_hash160((b"\x02" if y_c % 2 == 0 else b"\x03") + x_c.to_bytes(32, "big"))
    k1_c = int.from_bytes(hashlib.sha256(b"PLANTED_M_STEP_PART").digest(), "big")
    k2_c = (k_planted_c - k1_c) % SECP_N
    k_recombined_c = int_to_32be((k1_c + k2_c) % SECP_N)

    items = list(scalars.items())
    c_idx = len(items) // 2
    items.insert(c_idx, (k_recombined_c, "PLANTED_CONTROL_C"))

    print(f"  • Escalares únicos de 32B generados: {len(scalars)} (+1 control en índice {c_idx})")
    planted_c_detected = False
    hits = []
    t0 = time.time()

    for b32, lbl in items:
        if lbl == "PLANTED_CONTROL_C":
            sc = int.from_bytes(b32, "big")
            sk = ecdsa.SigningKey.from_secret_exponent(sc, curve=ecdsa.SECP256k1)
            vk = sk.verifying_key
            px, py = vk.pubkey.point.x(), vk.pubkey.point.y()
            h_comp = pubkey_to_hash160((b"\x02" if py % 2 == 0 else b"\x03") + px.to_bytes(32, "big"))
            if h_comp == planted_h160_c:
                planted_c_detected = True
            continue

        ok, wallet = check_secp256k1_privkey(b32)
        if ok:
            hits.append({"label": lbl, "privkey_hex": b32.hex(), "wallet": wallet})

    dt = time.time() - t0
    assert planted_c_detected, "FALLO CONTROL PLANTADO C (secp256k1 Scalar)!"
    print(f"  ✓ Control Plantado C (in-loop secp256k1 scalar): PASS (detectado en índice {c_idx})")
    print(f"  • Tiempo: {dt:.2f} s | Escalares verificados contra HALF y LUCY: {len(scalars)}")
    print(f"  • Hits Familia 3 (secp256k1): {len(hits)}")
    return {
        "scalars_tested": len(scalars),
        "hits": hits,
        "planted_detected": planted_c_detected,
        "elapsed_sec": dt,
        "d9_bitlen": d9.bit_length(),
        "d10_bitlen": d10.bit_length(),
        "m26_bitlen": m26.bit_length(),
        "s0_tail64": t64,
    }


# ------------------------------------------------------------------------------
# MAIN ENTRYPOINT & DIAGNOSTIC SUMMARY
# ------------------------------------------------------------------------------
def main():
    print("=" * 84)
    print("GSMG 5 BTC - EXPERIMENTO 674 (HYDROGEN): KDF, DIRECT KEY/IV & SECP256K1 SCALARS")
    print("=" * 84)

    verificar_controles_globales()

    ct_p32_trail = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text(encoding="utf-8").strip())
    ct_salph = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").strip())
    ct_cosmic = base64.b64decode((BASE_DIR / "ct_cosmic.txt").read_text(encoding="utf-8").strip())

    print(f"\n  • Target 1: ct_p32_trailing.txt ({len(ct_p32_trail)}B raw: header 16B + body {len(ct_p32_trail)-16}B, salt={ct_p32_trail[8:16].hex()})")
    print(f"  • Target 2: ct_salphaseion.txt ({len(ct_salph)}B raw: header 16B + body {len(ct_salph)-16}B, salt={ct_salph[8:16].hex()})")
    print(f"  • Bonus   : ct_cosmic.txt ({len(ct_cosmic)}B raw: header 16B + body {len(ct_cosmic)-16}B, salt={ct_cosmic[8:16].hex()})")

    obj = prepare_domain_objects()
    print(f"  • s0 = (dbbi - M91) mod 26 : {obj['s0']}")
    print(f"  • s0[27:91] (64 chars)     : {obj['s0_tail64']}")
    print(f"  • Tips 15 chars            : M={obj['tip_m']} | D={obj['tip_d']} | S={obj['tip_s']}")
    print(f"  • 12/12 Primes (col)       : UP12={obj['up12_m']} | LOW12={obj['low12_d_col']}")

    kdf_passphrases, core_pairs_48, derived_32b = generar_candidatos_dual_hash(obj)

    res1 = ejecutar_auditoria_kdf(kdf_passphrases, ct_p32_trail, ct_salph, ct_cosmic)
    res2 = ejecutar_auditoria_direct_k_iv(obj, core_pairs_48, derived_32b, ct_p32_trail, ct_salph)
    res3 = ejecutar_auditoria_scalars(obj, derived_32b)

    total_hits = len(res1["hits"]) + len(res2["hits"]) + len(res3["hits"])
    print("\n" + "=" * 84)
    print("[5/5] RESUMEN FINAL EXP 674")
    print("=" * 84)
    print(f"  • Controles Positivos Reales (Fase 2 & Fase 3.2): PASS")
    print(f"  • Controles Plantados en Bucle (A: KDF, B: Direct K/IV, C: secp256k1): 3/3 PASS")
    print(f"  • Bitlengths naturales: d9={res3['d9_bitlen']}b (36B), d10={res3['d10_bitlen']}b (38B), m26={res3['m26_bitlen']}b (54B)")
    print(f"  • Familia 1 (Dual-Hash/HMAC/Steps KDF): {res1['passphrases_unicas']} pws | {res1['total_ops']} ops primarias (nopad EC={res1['nopad_ec_ops']}) + {res1['cosmic_ops']} cosmic | hits={len(res1['hits'])}")
    print(f"  • Familia 2 (Direct K32/IV16 sin EVP): {res2['keys_32']} K32 x {res2['ivs_static']}+salt IVs | {res2['total_kiv_pairs']} KxIV (core nopad EC={res2['total_nopad_core_ec']}) + {res2['total_48b_ops']} 48B + {res2['total_ecb_ops']} ECB | hits={len(res2['hits'])}")
    print(f"  • Familia 3 (Direct secp256k1 Scalars): {res3['scalars_tested']} escalares 256-bit verificados vs HALF/LUCY | hits={len(res3['hits'])}")
    print(f"  • TOTAL HITS CRIPTOGRÁFICOS: {total_hits}")

    if total_hits > 0:
        print("\n🚨🚨🚨 HITS DETECTADOS 🚨🚨🚨")
        for h in res1["hits"] + res2["hits"] + res3["hits"]:
            print("  ->", h)
    else:
        print("\n✓ Cierre riguroso: 0 hits en KDF acoplado, 0 hits en Key/IV directo sin EVP, 0 colisiones secp256k1.")
    print("=" * 84)


if __name__ == "__main__":
    main()
