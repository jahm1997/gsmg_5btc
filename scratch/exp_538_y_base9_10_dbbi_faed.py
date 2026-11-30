# -*- coding: utf-8 -*-
"""
Auditoría matemática y criptoanalítica en gsmg_5btc:
1) Búsqueda exacta de objetos de longitud 538 (y 394, 176, 570, 91) en todas las fases resueltas.
2) Evaluación de flujo / Vigenère / Beaufort Base-9 (0..8 y biyectivo 1..9) y Base-10
   sobre dbbi (91c), faed (570c) y faed[:538] (538c), con controles positivos,
   controles nulos de barajados y evaluación en gsmg_oracle.py + secp256k1.
"""
from __future__ import annotations

import os
import re
import sys
import json
import time
import zlib
import gzip
import math
import base64
import random
import hashlib
import itertools
from pathlib import Path
import coincurve
import ecdsa

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle

def p(*args, **kwargs):
    kwargs.setdefault("flush", True)
    print(*args, **kwargs)

# ==============================================================================
# UTILIDADES BÁSICAS Y VALIDACIÓN EQUIVALENCIA COINCURVE <-> GSMG_ORACLE
# ==============================================================================

def load_b64_file(name: str) -> bytes:
    with open(BASE_DIR / name, "rb") as f:
        return base64.b64decode(b"".join(f.read().split()))

def decrypt_aes_raw_pkcs7(ct_raw: bytes, pw_bytes: bytes) -> bytes:
    salt = ct_raw[8:16]
    key, iv = gsmg_oracle.openssl_kdf(pw_bytes, salt, md="sha256")
    pt = gsmg_oracle.decrypt_aes_cbc(ct_raw[16:], key, iv)
    pad = pt[-1]
    assert 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad
    return pt[:-pad]

def h8_transform(b: bytes) -> bytes:
    """Invierte los bits dentro de cada byte y luego invierte el orden de los bytes."""
    return bytes(int(f"{x:08b}"[::-1], 2) for x in b)[::-1]

def bit_reverse_only(b: bytes) -> bytes:
    return bytes(int(f"{x:08b}"[::-1], 2) for x in b)

def int_to_bytes_be(n: int) -> bytes:
    if n == 0:
        return b"\x00"
    return n.to_bytes((n.bit_length() + 7) // 8, "big")

def measure_lengths(s: str) -> dict:
    no_nl = s.replace("\r", "").replace("\n", "")
    no_ws = re.sub(r"\s+", "", s)
    alpha = re.sub(r"[^A-Za-z]", "", s)
    alnum = re.sub(r"[^A-Za-z0-9]", "", s)
    return {
        "raw": len(s),
        "no_nl": len(no_nl),
        "no_ws": len(no_ws),
        "alpha": len(alpha),
        "alnum": len(alnum),
    }

SECP_N_BYTES = gsmg_oracle.SECP_N.to_bytes(32, "big")
ZERO_32 = b"\x00" * 32

def check_secp256k1_fast(k_bytes: bytes):
    """Chequeo SECP256K1 acelerado con libsecp256k1 (coincurve) equivalente a gsmg_oracle."""
    if len(k_bytes) != 32 or k_bytes == ZERO_32 or k_bytes >= SECP_N_BYTES:
        return False, None
    try:
        pk = coincurve.PublicKey.from_valid_secret(k_bytes)
        h_u = gsmg_oracle.pubkey_to_hash160(pk.format(compressed=False))
        if h_u == gsmg_oracle.HASH160_HALF:
            return True, "HALF (1GSMG1JC...)"
        if h_u == gsmg_oracle.HASH160_LUCY:
            return True, "LUCY (17ucy1K9...)"
        h_c = gsmg_oracle.pubkey_to_hash160(pk.format(compressed=True))
        if h_c == gsmg_oracle.HASH160_HALF:
            return True, "HALF (1GSMG1JC...)"
        if h_c == gsmg_oracle.HASH160_LUCY:
            return True, "LUCY (17ucy1K9...)"
    except Exception:
        pass
    return False, None

# Verificar equivalencia exacta entre coincurve y ecdsa (gsmg_oracle)
for _i in range(1, 6):
    _k = hashlib.sha256(f"equiv_test_{_i}".encode()).digest()
    _pk = coincurve.PublicKey.from_valid_secret(_k)
    _sk = ecdsa.SigningKey.from_secret_exponent(int.from_bytes(_k, "big"), curve=ecdsa.SECP256k1)
    assert _pk.format(compressed=False) == b"\x04" + _sk.verifying_key.to_string()
    assert gsmg_oracle.pubkey_to_hash160(_pk.format(compressed=False)) == gsmg_oracle.pubkey_to_hash160(b"\x04" + _sk.verifying_key.to_string())

def fast_eval_aes_with_oracle(ct_raw: bytes, pw: bytes):
    """
    Reproduce la lógica exacta de gsmg_oracle.evaluar_candidato_aes con criba coincurve
    para secp256k1 y delegación directa a gsmg_oracle.evaluar_candidato_aes ante cualquier
    condición positiva (PKCS#7+entropía, ASCII>=24, EBCDIC>=24 o secp256k1).
    """
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    key, iv = gsmg_oracle.openssl_kdf(pw, salt, md="sha256")
    pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, key, iv)

    pt_unpadded = gsmg_oracle.unpad_pkcs7(pt_nopad)
    if pt_unpadded is not None:
        if len(pt_unpadded) >= 32:
            for off in range(len(pt_unpadded) - 31):
                ok, _ = check_secp256k1_fast(pt_unpadded[off:off+32])
                if ok:
                    return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
        if gsmg_oracle.racha_imprimible(pt_unpadded) >= 24:
            return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
        for enc_name in ("cp037", "cp500"):
            eb = pt_unpadded.decode(enc_name, errors="ignore").encode("latin1")
            if gsmg_oracle.racha_imprimible(eb) >= 24:
                return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
        if len(pt_unpadded) >= 32:
            ent = gsmg_oracle.entropia_shannon(pt_unpadded)
            umbral_ent = min(6.8, math.log2(len(pt_unpadded)) - 0.8)
            if ent < umbral_ent:
                return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
        return None

    if gsmg_oracle.racha_imprimible(pt_nopad) >= 24:
        return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
    for enc_name in ("cp037", "cp500"):
        eb = pt_nopad.decode(enc_name, errors="ignore").encode("latin1")
        if gsmg_oracle.racha_imprimible(eb) >= 24:
            return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
    if len(pt_nopad) >= 32:
        offsets = [0, len(pt_nopad) - 32] if len(pt_nopad) > 64 else range(len(pt_nopad) - 31)
        for off in set(offsets):
            ok, _ = check_secp256k1_fast(pt_nopad[off:off+32])
            if ok:
                return gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
    return None

# ==============================================================================
# CARGA DE ARTEFACTOS AUTÉNTICOS DE TODAS LAS FASES
# ==============================================================================

PHASE1_ANS = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
PHASE2_ANS = "causality"
PHASE31_ANS = (
    "causalitySafenetLunaHSM11110"
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
    "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
    "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
)
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
SALPH_ENTRY_PREIMAGE = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
SALPH_ENTRY_HASH = hashlib.sha256(SALPH_ENTRY_PREIMAGE.encode()).hexdigest()

assert hashlib.sha256(PHASE31_ANS.encode()).hexdigest() == "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
assert SALPH_ENTRY_HASH == "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"

ct_p2 = load_b64_file("ct_phase2.txt")
ct_p3 = load_b64_file("ct_phase3.txt")
ct_p32 = load_b64_file("ct_phase32.txt")
ct_salph = load_b64_file("ct_salphaseion.txt")
ct_p32t = load_b64_file("ct_p32_trailing.txt")
ct_cosmic = load_b64_file("ct_cosmic.txt")

P2_bytes = decrypt_aes_raw_pkcs7(ct_p2, hashlib.sha256(PHASE2_ANS.encode()).hexdigest().encode())
P3_bytes = decrypt_aes_raw_pkcs7(ct_p3, hashlib.sha256(PHASE31_ANS.encode()).hexdigest().encode())
P32_bytes = decrypt_aes_raw_pkcs7(ct_p32, hashlib.sha256(PHASE32_ANS.encode()).hexdigest().encode())

P2_txt = P2_bytes.decode("latin1")
P3_full_txt = P3_bytes.decode("latin1")
P3_hdr_txt = P3_full_txt[:726]
P3_emb_txt = P3_full_txt[726:]
P32_txt = P32_bytes.decode("latin1")

monologue_txt = (BASE_DIR / "architect_full_monologue.txt").read_text(encoding="latin1")
sopa_raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="latin1")
sopa = "".join(sopa_raw.split())
theseed_html = (BASE_DIR / "theseedisplanted.html").read_text(encoding="utf-8", errors="replace")
grid_rows = json.loads((BASE_DIR / "tablero_genesis_14x14.json").read_text(encoding="utf-8"))

with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques = json.load(f)

DBBI = bloques["dbbi"]
FAED = bloques["faed"]
ABBA1 = bloques["abba1"]
assert len(DBBI) == 91 and len(FAED) == 570 and len(ABBA1) == 104
assert sopa[0:91] == DBBI and sopa[91:195] == ABBA1 and sopa[195:765] == FAED

def spiral_bits_from_grid(rows):
    color_to_bit = {"W": "0", "Y": "0", "F": "0", "K": "1", "B": "1"}
    arr = [[color_to_bit[c] for c in r] for r in rows]
    out = []
    while arr:
        out.extend(r.pop(0) for r in arr)
        if not arr or not arr[0]:
            break
        out.extend(arr.pop(-1))
        if not arr or not arr[0]:
            break
        out.extend(r.pop(-1) for r in reversed(arr))
        if not arr or not arr[0]:
            break
        out.extend(reversed(arr.pop(0)))
    return "".join(out)

SPIRAL_196 = spiral_bits_from_grid(grid_rows)
SPIRAL_192 = SPIRAL_196[:192]
SPIRAL_URL = "".join(chr(int(SPIRAL_192[i:i+8], 2)) for i in range(0, 192, 8))
assert SPIRAL_URL == "gsmg.io/theseedisplanted"

ROW_SUMS_LIST = [sum(1 for c in r if c in ("K", "B")) for r in grid_rows]
COL_SUMS_LIST = [sum(1 for r in range(14) if grid_rows[r][c] in ("K", "B")) for c in range(14)]
ROW_SUMS_STR = "".join(str(x) for x in ROW_SUMS_LIST)
COL_SUMS_STR = "".join(str(x) for x in COL_SUMS_LIST)
MATRIXSOM_STR = ROW_SUMS_STR + COL_SUMS_STR
assert MATRIXSOM_STR == "6108766549978798108108736759668"

VIC_TABLE_32 = {
    '0': 'F', '2': 'U', '3': 'B', '5': 'C', '6': 'D', '7': 'O', '8': 'R', '9': 'A',
    '10': '.', '11': 'L', '12': 'E', '13': 'T', '14': 'H', '15': 'I', '16': 'N',
    '17': 'G', '18': 'K', '19': 'Y',
    '40': 'M', '41': 'V', '42': 'P', '43': 'S', '44': '.', '45': 'J', '46': 'Q',
    '47': 'Z', '48': 'X', '49': 'W',
}

def decode_vic_digits(seq: str) -> str:
    i = 0
    res = []
    while i < len(seq):
        if seq[i] in ('1', '4'):
            if i + 1 < len(seq) and seq[i:i+2] in VIC_TABLE_32:
                res.append(VIC_TABLE_32[seq[i:i+2]])
                i += 2
            else:
                res.append('?')
                i += 1
        elif seq[i] in VIC_TABLE_32:
            res.append(VIC_TABLE_32[seq[i]])
            i += 1
        else:
            res.append('?')
            i += 1
    return "".join(res)

P32_lines = P32_txt.splitlines()
VIC149 = P32_lines[6]
M91 = decode_vic_digits(VIC149)
assert len(VIC149) == 149 and len(M91) == 91
PROSE_145 = P32_lines[8]
assert len(PROSE_145) == 145

# ==============================================================================
# TAREA 1: BÚSQUEDA DE LONGITUDES EN FASES RESUELTAS
# ==============================================================================
p("=" * 80)
p("TAREA 1: BÚSQUEDA DE OBJETOS DE LONGITUD 538 (Y 394, 176, 570, 91)")
p("=" * 80)

TARGETS_RANGES = [
    ("538", 534, 542),
    ("570", 566, 574),
    ("394", 390, 398),
    ("176", 172, 180),
    ("91", 89, 93),
]

def in_target_ranges(val: int):
    hits = []
    for label, lo, hi in TARGETS_RANGES:
        if lo <= val <= hi:
            exact = " [EXACTO]" if val == int(label) else ""
            hits.append(f"{label}{exact}")
    return hits

objects = []
def add_obj(phase: str, name: str, text: str):
    objects.append((phase, name, text))

# Fase 0
add_obj("F0", "SPIRAL_URL", SPIRAL_URL)
add_obj("F0", "SPIRAL_196_bits", SPIRAL_196)
add_obj("F0", "SPIRAL_192_bits", SPIRAL_192)
add_obj("F0", "grid_14x14_chars", "".join(grid_rows))
add_obj("F0", "ROW_SUMS", ROW_SUMS_STR)
add_obj("F0", "COL_SUMS", COL_SUMS_STR)
add_obj("F0", "MATRIXSOM_31d", MATRIXSOM_STR)
add_obj("F0", "SALPH_ENTRY_PREIMAGE", SALPH_ENTRY_PREIMAGE)
add_obj("F0", "SALPH_ENTRY_HASH", SALPH_ENTRY_HASH)
add_obj("F0", "matrixsumlist", "matrixsumlist")

gp_raw = (BASE_DIR / "gsmg_puzzle.html").read_bytes()
for dec_name, fn in [
    ("gzip", lambda b: gzip.decompress(b)),
    ("zlib", lambda b: zlib.decompress(b)),
    ("utf16", lambda b: b.decode("utf-16").encode("utf-8")),
]:
    try:
        dec = fn(gp_raw).decode("utf-8", errors="replace")
        add_obj("F0", f"gsmg_puzzle_{dec_name}", dec)
        break
    except Exception:
        pass
else:
    add_obj("F0", "gsmg_puzzle_latin1", gp_raw.decode("latin1"))

# Fase 1
add_obj("F1", "theseedisplanted.html_raw", theseed_html)
add_obj("F1", "PHASE1_ANS", PHASE1_ANS)
add_obj("F1", "PHASE2_REDIRECT_PATH", "choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself")
add_obj("F1", "PHASE2_REDIRECT_URL", "http://gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself")
f2_intro_text = '"1... are you looking for the private keymaker?" You come to me, without it. Come to me with it and you\'ll have the power to continue. It\'ll grant the first part. /(aaa, connected enf)\n\nCiphered with aes-256-cbc /w base64 sha-256(password)'
add_obj("F1/F2", "F2_page_intro", f2_intro_text)

# Fase 2
ct_p2_b64 = (BASE_DIR / "ct_phase2.txt").read_text(encoding="latin1").strip()
add_obj("F2", "ct_phase2_b64", ct_p2_b64)
add_obj("F2", "P2_full", P2_txt)
P2_lines = P2_txt.splitlines()
for idx, ln in enumerate(P2_lines, 1):
    add_obj("F2", f"P2_line{idx}", ln)
add_obj("F2", "P2_sin_ultima_linea", "\r\n".join(P2_lines[:-1]))
add_obj("F2", "P2_sin_primera_linea", "\r\n".join(P2_lines[1:]))
add_obj("F2", "P2_solo_ecuaciones_Q_B_H_S", "\r\n".join(P2_lines[2:6]))
add_obj("F2", "P2_plantilla_y_ecuaciones", "\r\n".join(P2_lines[1:6]))
add_obj("F2", "P2_prosa_y_plantilla", "\r\n".join(P2_lines[0:2]))
add_obj("F2", "P2_prosa_y_ultima", "\r\n".join([P2_lines[0], P2_lines[6]]))
add_obj("F2", "PHASE2_ANS", PHASE2_ANS)

# Fase 3
ct_p3_b64 = (BASE_DIR / "ct_phase3.txt").read_text(encoding="latin1").strip()
add_obj("F3", "ct_phase3_b64", ct_p3_b64)
add_obj("F3", "P3_full", P3_full_txt)
add_obj("F3", "P3_hdr_726B", P3_hdr_txt)
add_obj("F3", "P3_emb_b64", P3_emb_txt)
P3_hdr_nonempty = [ln for ln in P3_hdr_txt.splitlines() if ln.strip()]
for idx, ln in enumerate(P3_hdr_nonempty, 1):
    add_obj("F3", f"P3_hdr_para{idx}", ln)
    add_obj("F3", f"P3_hdr_para{idx}_sin_tag", ln.replace("/(aa,connected enf)", "").strip())

for r in range(2, len(P3_hdr_nonempty) + 1):
    for comb in itertools.combinations(range(len(P3_hdr_nonempty)), r):
        tag = "+".join(f"p{i+1}" for i in comb)
        add_obj("F3", f"P3_hdr_{tag}", "\r\n\r\n".join(P3_hdr_nonempty[i] for i in comb))
        add_obj("F3", f"P3_hdr_{tag}_sin_tag", " ".join(
            P3_hdr_nonempty[i].replace("/(aa,connected enf)", "").strip() for i in comb
        ))

add_obj("F3", "PHASE31_ANS", PHASE31_ANS)
p31_hex = PHASE31_ANS[PHASE31_ANS.find("0x")+2:PHASE31_ANS.find("B5KR")]
p31_times_rev = bytes.fromhex(p31_hex).decode("ascii")
add_obj("F3", "PHASE31_times_rev", p31_times_rev)
add_obj("F3", "PHASE31_times_fwd", p31_times_rev[::-1])
add_obj("F3", "PHASE32_ANS", PHASE32_ANS)

# Fase 3.2
add_obj("F3.2", "P32_full_2422B", P32_txt)
add_obj("F3.2", "P32_ZONA_A_447B", P32_txt[:447])
add_obj("F3.2", "P32_ZONA_B_1539B", P32_txt[447:1986])
add_obj("F3.2", "P32_ZONA_C_436B", P32_txt[1986:])
add_obj("F3.2", "P32_L1", P32_lines[0])
add_obj("F3.2", "P32_L3", P32_lines[2])
add_obj("F3.2", "P32_L5_ZONA_B_cifrado", P32_lines[4])
add_obj("F3.2", "P32_L5_monologo_descifrado", monologue_txt)
add_obj("F3.2", "P32_L7_VIC149", VIC149)
add_obj("F3.2", "P32_L7_M91", M91)
add_obj("F3.2", "P32_L9_prosa_145B", PROSE_145)
add_obj("F3.2", "P32_L11_12_trailing_b64", "".join(P32_lines[10:]))
add_obj("F3.2", "THEMATRIXHASYOU", "THEMATRIXHASYOU")

for cut_label, sub in [
    ("mono_desde_please", "pleaseifyoufindaway"),
    ("mono_desde_thefunction", "thefunctionoftheyou"),
    ("mono_desde_returntothesourcecodes", "returntothesourcecodes"),
]:
    idx = monologue_txt.find(sub)
    if idx >= 0:
        add_obj("F3.2", cut_label, monologue_txt[idx:])

p32_parts = [
    ("L1", P32_lines[0]),
    ("L3", P32_lines[2]),
    ("L5mono", monologue_txt),
    ("L7vic", VIC149),
    ("L7m91", M91),
    ("L9p145", PROSE_145),
    ("L11b64", "\r\n".join(P32_lines[10:])),
]
for r in range(2, len(p32_parts) + 1):
    for comb in itertools.combinations(p32_parts, r):
        names = [c[0] for c in comb]
        if "L7vic" in names and "L7m91" in names:
            continue
        add_obj("F3.2_comb", "+".join(names) + "_crlf2", "\r\n\r\n".join(c[1] for c in comb))
        add_obj("F3.2_comb", "+".join(names) + "_direct", "".join(c[1] for c in comb))

add_obj("F3.2", "P32_sin_ZONA_B", P32_txt[:447] + P32_txt[1986:])

# SalPhaseIon exterior y sopa
add_obj("Salph", "sopa_raw", sopa_raw)
add_obj("Salph", "sopa_sin_ws", sopa)
add_obj("Salph", "dbbi", DBBI)
add_obj("Salph", "abba1", ABBA1)
add_obj("Salph", "faed", FAED)
add_obj("Salph", "faed[:538]", FAED[:538])
add_obj("Salph", "faed_sin_eg", "".join(c for c in FAED if c not in ("e", "g")))
add_obj("Salph", "faed_solo_eg", "".join(c for c in FAED if c in ("e", "g")))
add_obj("Salph", "agda", sopa[766:829])
add_obj("Salph", "cfob", sopa[830:859])
add_obj("Salph", "sopa_sin_faed", sopa[:195] + sopa[765:])
add_obj("Salph", "sopa_desde_agda", sopa[766:])
add_obj("Salph", "sopa_desde_shabef", sopa[860:])
add_obj("Salph", "sopa_antes_faed", sopa[:195])
add_obj("Salph", "ct_salphaseion_b64", (BASE_DIR / "ct_salphaseion.txt").read_text().strip())
add_obj("Salph", "ct_cosmic_b64", (BASE_DIR / "ct_cosmic.txt").read_text().strip())
add_obj("Salph", "ct_p32_trailing_b64", (BASE_DIR / "ct_p32_trailing.txt").read_text().strip())

roses_poem = (
    "Roses are White but often Red.\n"
    "Yellow has a number and so does Blue.\n"
    "Go back to the first puzzle piece without further ado.\n\n"
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.\n\n"
    "Hush hush."
)
add_obj("Ext", "roses_poem_2020", roses_poem)
hint_2023 = (
    "yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang "
    "wewontgiveawaythepassword itsinfrontofyoureyesbutyourenotseeingit "
    "verylaststepisatruegiveaway promised"
)
add_obj("Ext", "hint_2023_02_23_161", hint_2023)
add_obj("Ext", "hint_2023_02_23_no_ws", hint_2023.replace(" ", ""))

inter_items = [
    ("P2", P2_txt),
    ("P3hdr", P3_hdr_txt),
    ("P31ans", PHASE31_ANS),
    ("P32ans", PHASE32_ANS),
    ("F1ans", PHASE1_ANS),
    ("ZONA_A", P32_txt[:447]),
    ("VIC149", VIC149),
    ("M91", M91),
    ("P145", PROSE_145),
    ("S_ext", sopa[766:]),
]
for r in range(2, 4):
    for comb in itertools.combinations(inter_items, r):
        nm = "+".join(x[0] for x in comb)
        add_obj("Inter", nm, "".join(x[1] for x in comb))

matches = []
all_measured = []
for phase, name, txt in objects:
    m = measure_lengths(txt)
    all_measured.append((phase, name, m))
    hit_cols = []
    for k in ("raw", "no_nl", "no_ws", "alpha", "alnum"):
        hs = in_target_ranges(m[k])
        if hs:
            hit_cols.append(f"{k}={m[k]}({'/'.join(hs)})")
    if hit_cols:
        matches.append((phase, name, m, hit_cols))

p(f"Total de objetos y combinaciones medidos: {len(all_measured)}")
p(f"Coincidencias exactas o cercanas en (534..542, 566..574, 390..398, 172..180, 89..93): {len(matches)}")
for phase, name, m, hit_cols in matches:
    p(f"  [{phase}] {name:42s} | raw={m['raw']:4d} no_nl={m['no_nl']:4d} no_ws={m['no_ws']:4d} alpha={m['alpha']:4d} alnum={m['alnum']:4d} -> {', '.join(hit_cols)}")

# ==============================================================================
# TAREA 2: FLUJO / VIGENÈRE / BEAUFORT BASE-9 Y BASE-10 SOBRE DBBI Y FAED
# ==============================================================================
p("\n" + "=" * 80)
p("TAREA 2: EVALUACIÓN BASE-9 Y BASE-10 SOBRE dbbi (91c), faed (570c) y faed[:538]")
p("=" * 80)

pw_p2_hex = hashlib.sha256(PHASE2_ANS.encode()).hexdigest().encode()
pw_p32_hex = hashlib.sha256(PHASE32_ANS.encode()).hexdigest().encode()
res_ctrl_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2_hex)
res_ctrl_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, pw_p32_hex)
assert res_ctrl_p2 and res_ctrl_p2["valido"] and res_ctrl_p2["tipo"] == "ASCII_TEXT"
assert res_ctrl_p32 and res_ctrl_p32["valido"] and res_ctrl_p32["tipo"] == "ASCII_TEXT"
assert fast_eval_aes_with_oracle(ct_p2, pw_p2_hex)["racha"] == res_ctrl_p2["racha"]
assert fast_eval_aes_with_oracle(ct_p32, pw_p32_hex)["racha"] == res_ctrl_p32["racha"]
p(f"Controles positivos activos (oráculo + puente C): P2={res_ctrl_p2['tipo']}(racha={res_ctrl_p2['racha']}), P32={res_ctrl_p32['tipo']}(racha={res_ctrl_p32['racha']})")

CANONICAL_KEYS = {
    "theseedisplanted": "theseedisplanted",
    "gsmgio_theseedisplanted": "gsmg.io/theseedisplanted",
    "PHASE1_ANS": PHASE1_ANS,
    "PHASE2_ANS": PHASE2_ANS,
    "PHASE31_ANS": PHASE31_ANS,
    "PHASE32_ANS": PHASE32_ANS,
    "THEMATRIXHASYOU": "THEMATRIXHASYOU",
    "M91": M91,
    "VIC149": VIC149,
    "matrixsumlist": "matrixsumlist",
    "MATRIXSOM_31d": MATRIXSOM_STR,
    "ROW_SUMS_15d": ROW_SUMS_STR,
    "COL_SUMS_16d": COL_SUMS_STR,
    "lastwordsbeforearchichoice": "lastwordsbeforearchichoice",
    "ciaobellao": "ciaobellao",
    "thispassword": "thispassword",
    "enter": "enter",
    "fourfirsthintisyourlastcommand": "fourfirsthintisyourlastcommand",
    "shabef": "shabef",
    "shabefanstoo": "shabefanstoo",
    "yellowblueprimes": "yellowblueprimes",
    "yinyang": "yinyang",
    "SALPH_ENTRY_PREIMAGE": SALPH_ENTRY_PREIMAGE,
    "PROSE_145": PROSE_145,
    "P32_ZONA_A": P32_txt[:447],
    "monologue": monologue_txt,
    "SPIRAL_196": SPIRAL_196,
    "SPIRAL_192": SPIRAL_192,
    "grid_bits_196": "".join("1" if c in ("K", "B") else "0" for c in "".join(grid_rows)),
    "const_puzzle_101010": "101010",
    "const_puzzle_82_45": "8245",
    "const_puzzle_2357": "2357",
    "const_puzzle_101_104_164_254": "101104164254",
    "const_puzzle_86_85_15_9_1": "86851591",
    "const_puzzle_ybp_idx_1based": "123467811121314161720235910151819212224",
    "const_puzzle_primes24_1based": "23571113171923293137414347535961677173798389",
    "pi_digits": "314159265358979323846264338327950288419716939937510",
    "dbbi": DBBI,
    "faed": FAED,
    "abba1": ABBA1,
}

HASH_BASES = [
    "theseedisplanted", "PHASE1_ANS", "PHASE2_ANS", "PHASE31_ANS", "PHASE32_ANS",
    "THEMATRIXHASYOU", "M91", "VIC149", "matrixsumlist", "MATRIXSOM_31d",
    "lastwordsbeforearchichoice", "ciaobellao", "thispassword",
    "SALPH_ENTRY_PREIMAGE", "fourfirsthintisyourlastcommand", "yellowblueprimes", "yinyang",
    "dbbi", "faed",
]
for hname in HASH_BASES:
    val = CANONICAL_KEYS[hname]
    hhex = hashlib.sha256(val.encode("latin1")).hexdigest()
    hdec = str(int(hhex, 16))
    CANONICAL_KEYS[f"sha256hex_{hname}"] = hhex
    CANONICAL_KEYS[f"sha256dec_{hname}"] = hdec

def key_to_numeric_streams(kname: str, kval: str):
    streams = {}
    alpha_only = [c for c in kval if "a" <= c.lower() <= "z"]
    alnum_only = [c for c in kval if c.isalnum()]
    digits_all = [int(c) for c in kval if c.isdigit()]
    digits_1_9 = [int(c) for c in kval if "1" <= c <= "9"]

    if alpha_only:
        streams["az_m9"] = ("mod9_08", [(ord(c.lower()) - 97) % 9 for c in alpha_only])
        streams["az_m9_19"] = ("mod9_19", [((ord(c.lower()) - 97) % 9) + 1 for c in alpha_only])
        streams["az_m10"] = ("mod10", [(ord(c.lower()) - 97) % 10 for c in alpha_only])

    if alnum_only and alnum_only != alpha_only and not kname.startswith("sha256hex_"):
        streams["alnum_m9"] = ("mod9_08", [((ord(c.lower()) - 97) % 9) if c.isalpha() else (int(c) % 9) for c in alnum_only])
        streams["alnum_m10"] = ("mod10", [((ord(c.lower()) - 97) % 10) if c.isalpha() else int(c) for c in alnum_only])

    b_raw = kval.encode("latin1")
    streams["ascii_m9"] = ("mod9_08", [b % 9 for b in b_raw])
    streams["ascii_m9_19"] = ("mod9_19", [((b - 1) % 9) + 1 for b in b_raw])
    streams["ascii_m10"] = ("mod10", [b % 10 for b in b_raw])

    if len(digits_all) >= 6:
        streams["dec_m10"] = ("mod10", digits_all)
        streams["dec_m9"] = ("mod9_08", [d % 9 for d in digits_all])
    if len(digits_1_9) >= 6:
        streams["dec19_m9_19"] = ("mod9_19", digits_1_9)
        streams["dec19_m10"] = ("mod10", digits_1_9)

    if kname.startswith("sha256hex_"):
        nibbles = [int(c, 16) for c in kval]
        streams["hex_m9"] = ("mod9_08", [x % 9 for x in nibbles])
        streams["hex_m9_19"] = ("mod9_19", [(x % 9) + 1 for x in nibbles])
        streams["hex_m10"] = ("mod10", [x % 10 for x in nibbles])

    return streams

TARGETS_TXT = {
    "dbbi": DBBI,
    "faed570": FAED,
    "faed538": FAED[:538],
}

sys.set_int_max_str_digits(10000)

t0 = time.time()
total_transforms = 0
unique_outputs = {
    (tname, bmode): {}
    for tname in TARGETS_TXT
    for bmode in ("base9_08", "base9_19", "base10")
}

for kname, kval in CANONICAL_KEYS.items():
    streams = key_to_numeric_streams(kname, kval)
    for sname, (mtype, kseq) in streams.items():
        if not kseq:
            continue
        L = len(kseq)
        for tname, cstr in TARGETS_TXT.items():
            N = len(cstr)
            c0 = [ord(ch) - 97 for ch in cstr]
            c1 = [ord(ch) - 96 for ch in cstr]
            if mtype == "mod9_08":
                ops = [
                    ("add", [(c0[i] + kseq[i % L]) % 9 for i in range(N)]),
                    ("sub", [(c0[i] - kseq[i % L]) % 9 for i in range(N)]),
                    ("beau", [(kseq[i % L] - c0[i]) % 9 for i in range(N)]),
                ]
                bmode = "base9_08"
                for op_name, out in ops:
                    total_transforms += 1
                    s = "".join(str(x) for x in out)
                    unique_outputs[(tname, bmode)].setdefault(s, (kname, f"{kname}:{sname}:{op_name}"))
            elif mtype == "mod9_19":
                ops = [
                    ("add_id1", [((c1[i] - 1 + kseq[i % L] - 1) % 9) + 1 for i in range(N)]),
                    ("add_id9", [((c1[i] + kseq[i % L] - 1) % 9) + 1 for i in range(N)]),
                    ("sub", [((c1[i] - kseq[i % L]) % 9) + 1 for i in range(N)]),
                    ("beau", [((kseq[i % L] - c1[i]) % 9) + 1 for i in range(N)]),
                ]
                bmode = "base9_19"
                for op_name, out in ops:
                    total_transforms += 1
                    s = "".join(str(x) for x in out)
                    unique_outputs[(tname, bmode)].setdefault(s, (kname, f"{kname}:{sname}:{op_name}"))
            elif mtype == "mod10":
                for cmap_lbl, c_arr in (("c08", c0), ("c19", c1)):
                    ops = [
                        (f"add_{cmap_lbl}", [(c_arr[i] + kseq[i % L]) % 10 for i in range(N)]),
                        (f"sub_{cmap_lbl}", [(c_arr[i] - kseq[i % L]) % 10 for i in range(N)]),
                        (f"beau_{cmap_lbl}", [(kseq[i % L] - c_arr[i]) % 10 for i in range(N)]),
                    ]
                    bmode = "base10"
                    for op_name, out in ops:
                        total_transforms += 1
                        s = "".join(str(x) for x in out)
                        unique_outputs[(tname, bmode)].setdefault(s, (kname, f"{kname}:{sname}:{op_name}"))

p(f"Transformaciones totales ejecutadas: {total_transforms}")
for (tname, bmode), d in unique_outputs.items():
    p(f"  Salidas únicas ({tname}, {bmode}): {len(d)}")

# ==============================================================================
# EVALUACIÓN (a) BIGINT Y (b) VIC_TABLE_32
# ==============================================================================
p("\n--- (a) BigInt Base-9 / Base-10 -> ASCII / H8 (racha_imprimible >= 14) y (b) VIC_TABLE_32 ---")

max_racha_all = {tname: {"best": 0, "best_info": "", "hits_14": []} for tname in TARGETS_TXT}
max_racha_nontrivial = {tname: {"best": 0, "best_info": "", "hits_14": []} for tname in TARGETS_TXT}
vic_hits = []
oracle_candidates = {}
secp_byte_candidates = []

COMMON_WORDS = ("THE", "AND", "FOR", "ARE", "YOU", "NOT", "KEY", "WITH", "THIS", "THAT", "FROM", "HAVE", "PRIVATE", "PRIME", "ZERO", "YIN", "YANG", "HAL", "LUCY")

def is_trivial_self(tname: str, kname: str, seq_str: str) -> bool:
    if len(set(seq_str)) <= 1:
        return True
    if (tname == "dbbi" and kname == "dbbi") or (tname.startswith("faed") and kname == "faed"):
        return True
    return False

def eval_bigint_variants(seq_str: str, bmode: str, origin: str, tname: str, nontrivial: bool):
    bases = []
    if bmode == "base9_08":
        bases.append(("B9", int(seq_str, 9)))
        bases.append(("B10", int(seq_str, 10)))
    elif bmode == "base9_19":
        bases.append(("B10", int(seq_str, 10)))
        shifted = "".join(str(int(ch) - 1) for ch in seq_str)
        bases.append(("B9shift", int(shifted, 9)))
    else:
        bases.append(("B10", int(seq_str, 10)))

    for blabel, val in bases:
        b_be = int_to_bytes_be(val)
        b_h8 = h8_transform(b_be)
        b_rev = b_be[::-1]
        b_bitrev = bit_reverse_only(b_be)
        for vlabel, bdata in (("BE", b_be), ("H8", b_h8), ("REV", b_rev), ("BITREV", b_bitrev)):
            r = gsmg_oracle.racha_imprimible(bdata)
            info = f"{origin}|{blabel}|{vlabel}"
            if r > max_racha_all[tname]["best"]:
                max_racha_all[tname]["best"] = r
                max_racha_all[tname]["best_info"] = info
            if r >= 14:
                max_racha_all[tname]["hits_14"].append((r, info, bdata[:40]))
            if nontrivial:
                if r > max_racha_nontrivial[tname]["best"]:
                    max_racha_nontrivial[tname]["best"] = r
                    max_racha_nontrivial[tname]["best_info"] = info
                if r >= 14:
                    max_racha_nontrivial[tname]["hits_14"].append((r, info, bdata[:40]))
            if vlabel in ("BE", "H8") and len(bdata) >= 32:
                secp_byte_candidates.append((info, bdata))
        oracle_candidates.setdefault(b_be.hex().encode("ascii"), f"{origin}:{blabel}:hex")
        oracle_candidates.setdefault(b_h8.hex().encode("ascii"), f"{origin}:{blabel}:h8hex")

for (tname, bmode), d in unique_outputs.items():
    for seq_str, (kname, origin) in d.items():
        full_origin = f"{tname}:{origin}"
        oracle_candidates.setdefault(seq_str.encode("ascii"), full_origin + ":digits")
        if bmode == "base9_08":
            letters = "".join(chr(97 + int(x)) for x in seq_str)
            oracle_candidates.setdefault(letters.encode("ascii"), full_origin + ":ai0")
        elif bmode == "base9_19":
            letters = "".join(chr(96 + int(x)) for x in seq_str)
            oracle_candidates.setdefault(letters.encode("ascii"), full_origin + ":ai1")
        else:
            letters = "".join("o" if x == "0" else chr(96 + int(x)) for x in seq_str)
            oracle_candidates.setdefault(letters.encode("ascii"), full_origin + ":aio")

        nontrivial = not is_trivial_self(tname, kname, seq_str)
        eval_bigint_variants(seq_str, bmode, full_origin, tname, nontrivial)

        vic_dec = decode_vic_digits(seq_str)
        vic_clean = vic_dec.replace("?", "").replace(".", "")
        w_hits = sum(1 for w in COMMON_WORDS if w in vic_clean)
        q_ratio = vic_dec.count("?") / max(1, len(vic_dec))
        if len(vic_clean) >= 14 and (q_ratio == 0.0 and w_hits >= 3):
            vic_hits.append((tname, origin, len(vic_clean), w_hits, vic_clean[:60]))
        if vic_clean:
            oracle_candidates.setdefault(vic_clean.encode("ascii"), full_origin + ":vic")
            oracle_candidates.setdefault(vic_clean.lower().encode("ascii"), full_origin + ":vic_lower")

p("  [Global incl. auto-operación C op C]:")
for tname, st in max_racha_all.items():
    p(f"    {tname:8s}: max_racha = {st['best']:2d} ({st['best_info']}), hits >= 14: {len(st['hits_14'])}")
p("  [No trivial, excl. C op C]:")
for tname, st in max_racha_nontrivial.items():
    p(f"    {tname:8s}: max_racha = {st['best']:2d} ({st['best_info']}), hits >= 14: {len(st['hits_14'])}")
    for r, info, snip in st["hits_14"][:5]:
        p(f"      HIT>=14: racha={r} | {info} | {snip!r}")

# Inspeccionar el máximo no trivial de dbbi
dbbi_best_key = "101010"
for seq_str, (kname, origin) in unique_outputs[("dbbi", "base10")].items():
    if "MATRIXSOM_31d:dec19_m10:add_c08" in origin:
        b = int_to_bytes_be(int(seq_str, 10))
        p(f"  Inspección max_racha dbbi (13): bytes={b!r}")
        break

p(f"  VIC_TABLE_32 hits (sin '?' y >=3 palabras comunes): {len(vic_hits)}")
for vh in vic_hits[:10]:
    p("   ", vh)

# Control nulo de barajados
p("\n--- Control Nulo de Barajados (1.000 barajados por objetivo) ---")
rng = random.Random(20261126)
N_SHUFFLES = 1000
for tname, cstr in TARGETS_TXT.items():
    chars = list(cstr)
    dist_b9 = []
    dist_b10 = []
    for _ in range(N_SHUFFLES):
        rng.shuffle(chars)
        s0 = "".join(str(ord(c) - 97) for c in chars)
        s1 = "".join(str(ord(c) - 96) for c in chars)
        b9 = int_to_bytes_be(int(s0, 9))
        b10 = int_to_bytes_be(int(s1, 10))
        r9 = max(gsmg_oracle.racha_imprimible(b9), gsmg_oracle.racha_imprimible(h8_transform(b9)),
                 gsmg_oracle.racha_imprimible(b9[::-1]), gsmg_oracle.racha_imprimible(bit_reverse_only(b9)))
        r10 = max(gsmg_oracle.racha_imprimible(b10), gsmg_oracle.racha_imprimible(h8_transform(b10)),
                  gsmg_oracle.racha_imprimible(b10[::-1]), gsmg_oracle.racha_imprimible(bit_reverse_only(b10)))
        dist_b9.append(r9)
        dist_b10.append(r10)
    obs_nt = max_racha_nontrivial[tname]["best"]
    comb = dist_b9 + dist_b10
    p_ge = sum(1 for x in comb if x >= obs_nt) / len(comb)
    p(f"  {tname:8s}: obs_nontrivial={obs_nt} | nulo_B9 mean={sum(dist_b9)/N_SHUFFLES:.2f} max={max(dist_b9)} | nulo_B10 mean={sum(dist_b10)/N_SHUFFLES:.2f} max={max(dist_b10)} | p(>={obs_nt})={p_ge:.4f}")

# ==============================================================================
# EVALUACIÓN (c) EN GSMG_ORACLE.PY Y SECP256K1
# ==============================================================================
p(f"\n--- (c) Evaluación en gsmg_oracle.py y secp256k1 (payloads únicos={len(oracle_candidates)}) ---")

candados = {
    "ct_salphaseion.txt": ct_salph,
    "ct_p32_trailing.txt": ct_p32t,
    "ct_cosmic.txt": ct_cosmic,
}

aes_evals = 0
aes_hits = []
planted_ok = 0

t_aes0 = time.time()
items_list = list(oracle_candidates.items())
for idx, (bpay, origin) in enumerate(items_list):
    for fmt, pw in (("raw", bpay), ("sha256hex", hashlib.sha256(bpay).hexdigest().encode("ascii"))):
        for cname, ct_raw in candados.items():
            aes_evals += 1
            res = fast_eval_aes_with_oracle(ct_raw, pw)
            if res is not None:
                aes_hits.append((cname, origin, fmt, res["tipo"], res.get("racha"), res.get("entropia")))
    if idx == 0:
        if fast_eval_aes_with_oracle(ct_p2, pw_p2_hex) is not None:
            planted_ok += 1
        if fast_eval_aes_with_oracle(ct_p32, pw_p32_hex) is not None:
            planted_ok += 1
    if (idx + 1) % 15000 == 0:
        p(f"  progreso AES: {idx+1}/{len(items_list)} payloads ({aes_evals} ops, {time.time()-t_aes0:.1f}s)")

t_aes1 = time.time()
p(f"Controles plantados en bucle AES: {planted_ok}/2")
p(f"Evaluaciones AES completadas: {aes_evals} en {t_aes1 - t_aes0:.2f}s | Hits oráculo: {len(aes_hits)}")
for h in aes_hits[:20]:
    p("  AES HIT:", h)

unique_secp_chunks = {}
for info, bdata in secp_byte_candidates:
    if len(bdata) == 32:
        unique_secp_chunks.setdefault(bdata, info + "[0:32]")
    elif len(bdata) > 32:
        unique_secp_chunks.setdefault(bdata[:32], info + "[0:32]")
        unique_secp_chunks.setdefault(bdata[-32:], info + "[-32:]")
        if len(bdata) <= 40:
            for off in range(1, len(bdata) - 32):
                unique_secp_chunks.setdefault(bdata[off:off+32], info + f"[{off}:{off+32}]")

for bpay, origin in items_list:
    if any(origin.endswith(suf) for suf in (":digits", ":ai0", ":ai1", ":aio", ":vic")):
        d32 = hashlib.sha256(bpay).digest()
        unique_secp_chunks.setdefault(d32, origin + ":sha256_raw32")

secp_evals = 0
secp_hits = []
t_sec0 = time.time()
for chunk32, info in unique_secp_chunks.items():
    secp_evals += 1
    ok, wallet = check_secp256k1_fast(chunk32)
    if ok:
        ok_of, w_of = gsmg_oracle.check_secp256k1_privkey(chunk32)
        secp_hits.append((wallet, w_of, info, chunk32.hex()))
t_sec1 = time.time()

p(f"Evaluaciones secp256k1 completadas: {secp_evals} en {t_sec1 - t_sec0:.2f}s | Hits secp256k1: {len(secp_hits)}")
for sh in secp_hits:
    p("  SECP256K1 HIT:", sh)

p(f"\nTiempo total: {time.time() - t0:.2f}s")
