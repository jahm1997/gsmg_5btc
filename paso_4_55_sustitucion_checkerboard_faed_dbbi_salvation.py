# -*- coding: utf-8 -*-
"""
Paso 4.55: Criptoanálisis de Sustitución del Straddling Checkerboard sobre faed (436 Tokens)
con la Semilla de 24 Celdas de dbbi, Bipartición de 64 Caracteres hacia el Texto Plano
'yinyang' en Gate 2 (ct_salphaseion.txt) y Claves de HALF y LUCY en Gate 1 (ct_p32_trailing.txt)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Isomorfismo seccional biyectivo 436 <-> 436:
      p32_trail: 4 + 149 + 4 + 145 + 4 + 64 + 2 + 64 = 436 bytes
      tokens_faed: 4 + 149 + 4 + 145 + 4 + 64 + 2 + 64 = 436 tokens
  - Control 4: Isomorfía de las 24 posiciones primas de dbbi:
      pi(91) = 24, exactamente 15 primos {b,c,e,g} y 9 no-primos {a,f,h,i} (Génesis)
      Suma Blue = 52, Suma Yellow = 53
  - Control 5: Bipartición y dimensiones Sad Board 7-9-9-1:
      r0 = "FUBCDOR" (7), r1 = "ALETHINGK" (9), r2 = "YMVPSJQZX" (9), rem = "W" (1)
      Tokens Fila 0 (7), Fila 1 (9), Fila 2 (9)
  - Control 6: Verificación estructural de candados (salphaseion 96B, p32_trailing 96B, cosmic 1344B)
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import itertools

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md="sha256", key_len=32, iv_len=16):
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md="sha256"):
    if len(ct_raw) < 16 or ct_raw[:8] != b"Salted__":
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    key, iv = openssl_kdf(password_bytes, salt, md=md, key_len=32, iv_len=16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    try:
        pt_padded = decryptor.update(ciphertext) + decryptor.finalize()
    except Exception:
        return None
    if not pt_padded:
        return None
    pad_len = pt_padded[-1]
    pt_unpadded = None
    valid_pad = False
    if 1 <= pad_len <= 16:
        if pt_padded[-pad_len:] == bytes([pad_len] * pad_len):
            pt_unpadded = pt_padded[:-pad_len]
            valid_pad = True
    racha = 0
    max_racha = 0
    for b in pt_padded:
        if 32 <= b <= 126 or b in (9, 10, 13):
            racha += 1
            if racha > max_racha:
                max_racha = racha
        else:
            racha = 0
    return {
        "pt_padded": pt_padded,
        "pt_unpadded": pt_unpadded,
        "valid_pad": valid_pad,
        "racha": max_racha,
        "md": md
    }

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_trail = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648 and res_p2.get("valid_pad")
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, padding válido")

# Control 2: Phase 3.2
pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447 and res_p32.get("valid_pad")
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, padding válido")

# Control 3: Isomorfismo seccional biyectivo 436 <-> 436
pt_p32 = res_p32["pt_unpadded"]
p32_trail_bytes = pt_p32[1986:]
assert len(p32_trail_bytes) == 436

sec_0_cr1 = p32_trail_bytes[0:4]
sec_1_vic = p32_trail_bytes[4:153]
sec_2_cr2 = p32_trail_bytes[153:157]
sec_3_chs = p32_trail_bytes[157:302]
sec_4_cr3 = p32_trail_bytes[302:306]
sec_5a_b64 = p32_trail_bytes[306:370]
sec_5_cr4 = p32_trail_bytes[370:372]
sec_5b_b64 = p32_trail_bytes[372:436]

assert sec_0_cr1 == b"\r\n\r\n"
assert len(sec_1_vic) == 149
assert sec_2_cr2 == b"\r\n\r\n"
assert len(sec_3_chs) == 145
assert sec_4_cr3 == b"\r\n\r\n"
assert len(sec_5a_b64) == 64
assert sec_5_cr4 == b"\r\n"
assert len(sec_5b_b64) == 64

with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
faed = soup_data["faed"]
abba1 = soup_data["abba1"]

tokens_faed = []
idx = 0
while idx < len(faed):
    c = faed[idx]
    if c in ('g', 'i'):
        tokens_faed.append(c + faed[idx+1])
        idx += 2
    else:
        tokens_faed.append(c)
        idx += 1

assert len(tokens_faed) == 436
tok_sec_0 = tokens_faed[0:4]
tok_sec_1 = tokens_faed[4:153]
tok_sec_2 = tokens_faed[153:157]
tok_sec_3 = tokens_faed[157:302]
tok_sec_4 = tokens_faed[302:306]
tok_sec_5a = tokens_faed[306:370]
tok_sec_5_cr4 = tokens_faed[370:372]
tok_sec_5b = tokens_faed[372:436]

assert tok_sec_0 == ['f', 'a', 'e', 'd']
assert len(tok_sec_1) == 149
assert len(tok_sec_2) == 4
assert len(tok_sec_3) == 145
assert len(tok_sec_4) == 4
assert len(tok_sec_5a) == 64
assert tok_sec_5_cr4 == ['c', 'e']
assert len(tok_sec_5b) == 64

print(f"  [CONTROL 3] Isomorfismo seccional biyectivo 436 <-> 436 verificado:")
print(f"              p32_trail: 4 + 149 + 4 + 145 + 4 + 64 + 2 + 64 = 436 bytes")
print(f"              tokens_faed: 4 + 149 + 4 + 145 + 4 + 64 + 2 + 64 = 436 tokens")

# Control 4: Isomorfía de las 24 posiciones primas de dbbi
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0: return False
    return True

primes_91 = [p for p in range(1, 92) if is_prime(p)]
assert len(primes_91) == 24
chars_24 = "".join(dbbi[p-1] for p in primes_91)
assert len(chars_24) == 24
assert chars_24 == "bbbbbgaehgbhhfffccecebia"

prime_chars = [c for c in chars_24 if c in ('b', 'c', 'e', 'g')]
nonprime_chars = [c for c in chars_24 if c in ('a', 'f', 'h', 'i')]
assert len(prime_chars) == 15
assert len(nonprime_chars) == 9

char_vals = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5, 'f': 6, 'g': 7, 'h': 8, 'i': 9}
sum_blue = sum(char_vals[c] for c in prime_chars)
sum_yellow = sum(char_vals[c] for c in nonprime_chars)
assert sum_blue == 52
assert sum_yellow == 53
print(f"  [CONTROL 4] Isomorfía de las 24 celdas de dbbi verificada:")
print(f"              15 Blue (primos) = {sum_blue}, 9 Yellow (no-primos) = {sum_yellow}")

# Control 5: Sad Board 7-9-9-1
sad_board = "FUBCDORALETHINGKYMVPSJQZXW"
r0 = sad_board[:7]
r1 = sad_board[7:16]
r2 = sad_board[16:25]
rem = sad_board[25:]
assert r0 == "FUBCDOR" and len(r0) == 7
assert r1 == "ALETHINGK" and len(r1) == 9
assert r2 == "YMVPSJQZX" and len(r2) == 9
assert rem == "W" and len(rem) == 1

row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
assert len(board_order_toks) == 25
print(f"  [CONTROL 5] Sad Board 7-9-9-1 y 25 tokens de checkerboard verificados al 100%")

# Control 6: Verificación de candados objetivo
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__" and ct_cosmic[8:16].hex() == "2d3f6fe06dc950e6"
assert len(ct_salph) == 96 and ct_salph[:8] == b"Salted__" and ct_salph[8:16].hex() == "3ab585348552415d"
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__" and ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
print(f"  [CONTROL 6] Candados ct_salphaseion, ct_p32_trailing y ct_cosmic verificados al 100%")

# =============================================================================
# 2. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS: STRADDLING CHECKERBOARD + DBBI SEED
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS: STRADDLING CHECKERBOARD + DBBI SEED")
print("=" * 80)

candidatos_base = set()

def add_cand(c):
    if c is None: return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

# Función para construir un alfabeto de 25 caracteres a partir de una palabra clave y una letra omitida
def make_alpha_25(keyword, missing='W', alphabet_base=sad_board):
    seen = set()
    res = []
    for c in keyword.upper():
        if c in alphabet_base and c != missing and c not in seen:
            seen.add(c)
            res.append(c)
    for c in alphabet_base:
        if c != missing and c not in seen:
            seen.add(c)
            res.append(c)
    return "".join(res)

# Alfabetos de 25 caracteres para probar
alphabets_25 = []

# 1. Sad Board con divisiones canónicas y variaciones de letra omitida
for miss in ['W', 'J', 'Q', 'Z', 'X']:
    sb_no = sad_board.replace(miss, "")
    alphabets_25.append((f"sadboard_no_{miss}", sb_no))
    alphabets_25.append((f"sadboard_no_{miss}_rev", sb_no[::-1]))

# 2. Alfabetos basados en las 24 celdas de dbbi (chars_24)
# unique chars in chars_24: 'b', 'g', 'a', 'e', 'h', 'f', 'c', 'i'
unique_dbbi = ""
for c in chars_24:
    if c not in unique_dbbi:
        unique_dbbi += c

# Claves candidatas fundamentadas en la arquitectura demostrada
keywords_puzzle = [
    "YELLOWBLUEPRIMES",
    "SALPHASEION",
    "SALVATION",
    "YINYANG",
    "THISPASSWORD",
    "MATRIXSUMLIST",
    "CIAOBELLAO",
    "DESK",
    "YOUWON",
    "GENESIS",
    "CAUSALITY",
    "SHABEF",
    "FUBCDOR",
    "ALETHINGK",
    "YMVPSJQZX",
    "ATONESI",
    "ESTONIA",
    "SENORITA",
    "ETAOINR",
    unique_dbbi.upper(),
    "".join(prime_chars).upper(),
    "".join(nonprime_chars).upper()
]

for kw in keywords_puzzle:
    for miss in ['W', 'J', 'Q', 'X']:
        a25 = make_alpha_25(kw, missing=miss, alphabet_base=sad_board)
        if len(a25) == 25:
            alphabets_25.append((f"kw_{kw}_no_{miss}", a25))

# 3. Decodificación de tokens_faed con cada alfabeto de 25 caracteres
print(f"  Generando decodificaciones con {len(alphabets_25)} alfabetos de checkerboard...")

for name, alpha in alphabets_25:
    tbl = {t: ch for t, ch in zip(board_order_toks, alpha)}
    
    # Decodificación completa de los 436 tokens
    dec_full = "".join(tbl.get(t, "?") for t in tokens_faed)
    
    # Secciones específicas:
    dec_s5a = dec_full[306:370]  # 64 chars
    dec_s5b = dec_full[372:436]  # 64 chars
    dec_s5_combined = dec_s5a + dec_s5b # 128 chars
    dec_tail64 = dec_full[-64:]  # 64 chars
    
    add_cand(dec_s5a)
    add_cand(dec_s5a.lower())
    add_cand(dec_s5b)
    add_cand(dec_s5b.lower())
    add_cand(dec_s5_combined)
    add_cand(dec_s5_combined.lower())
    add_cand(dec_tail64)
    add_cand(dec_tail64.lower())
    
    # Bipartición de dec_s5a y dec_s5b en mitades de 32 bytes (T1, T2)
    t1_a, t2_a = dec_s5a[:32], dec_s5a[32:]
    t1_b, t2_b = dec_s5b[:32], dec_s5b[32:]
    
    add_cand(t1_a)
    add_cand(t2_a)
    add_cand(t1_b)
    add_cand(t2_b)
    add_cand(f"{t1_a}{t2_a}")
    add_cand(f"{t2_a}{t1_a}")
    add_cand(f"{t1_b}{t2_b}")
    add_cand(f"{t2_b}{t1_b}")
    add_cand(f"{t1_b} {t2_b}")
    add_cand(f"{t1_b}\n{t2_b}")
    add_cand(f"{t1_b}\r\n{t2_b}")
    add_cand(f"{t1_b}enter{t2_b}")
    add_cand(f"{t1_b}\nenter\n{t2_b}")

# 4. Modulación aditiva / Vigenère entre tokens y chars_24 (24 celdas Génesis)
print("  Aplicando modulación aditiva de chars_24 (24 celdas Génesis)...")
tok2idx = {t: i for i, t in enumerate(board_order_toks)}
idx2tok = {i: t for i, t in enumerate(board_order_toks)}

# Vector de 24 desplazamientos derivados de chars_24
shift_24 = [ord(c) - ord('a') for c in chars_24]

# Modulaciones mod 25 sobre los 436 tokens
tokens_mod_sub = []
tokens_mod_add = []
for i, t in enumerate(tokens_faed):
    idx_t = tok2idx.get(t, 0)
    sh = shift_24[i % 24]
    tokens_mod_sub.append(idx2tok[(idx_t - sh) % 25])
    tokens_mod_add.append(idx2tok[(idx_t + sh) % 25])

# Decodificar con Sad Board canónico
tbl_sb = {t: ch for t, ch in zip(board_order_toks, sad_board[:25])}
dec_mod_sub = "".join(tbl_sb.get(t, "?") for t in tokens_mod_sub)
dec_mod_add = "".join(tbl_sb.get(t, "?") for t in tokens_mod_add)

for d in [dec_mod_sub, dec_mod_add]:
    s5a = d[306:370]
    s5b = d[372:436]
    add_cand(s5a)
    add_cand(s5a.lower())
    add_cand(s5b)
    add_cand(s5b.lower())
    add_cand(s5a[:32])
    add_cand(s5a[32:])
    add_cand(s5b[:32])
    add_cand(s5b[32:])
    add_cand(f"{s5b[:32]}{s5b[32:]}")
    add_cand(f"{s5b[:32]} {s5b[32:]}")
    add_cand(f"{s5b[:32]}\n{s5b[32:]}")
    add_cand(f"{s5b[:32]}enter{s5b[32:]}")

# 5. Modulaciones con Directivas de Terminal y Salvación ('yinyang', 'salvation', 'DESK')
directivas = [
    "yinyang",
    "salvation",
    "thispassword",
    "enter",
    "matrixsumlist",
    "ciaobellao",
    "DESK",
    "42",
    "#FEFEFE",
    "104",
    "64"
]

# Probar prefijos/sufijos de directivas sobre las mejores decodificaciones de s5b (con testigo DESK)
sample_s5b = [
    dec_full[372:436],
    dec_mod_sub[372:436],
    dec_mod_add[372:436]
]

for s in sample_s5b:
    for d in directivas:
        add_cand(f"{s}{d}")
        add_cand(f"{d}{s}")
        add_cand(f"{s}_{d}")
        add_cand(f"{s} {d}")
        add_cand(f"{s[:32]}{d}{s[32:]}")
        add_cand(f"{s[:32]}_{d}_{s[32:]}")

# 6. Conversión BigInt Decimal -> Hex -> Bytes sobre las 24 celdas y s5b
try:
    dec_digits_24 = "".join(str(char_vals[c]) for c in chars_24)
    h_24 = hex(int(dec_digits_24))[2:]
    if len(h_24) % 2 != 0: h_24 = '0' + h_24
    add_cand(h_24)
    add_cand(bytes.fromhex(h_24).hex())
except Exception:
    pass

print(f"  Total de candidatos base consolidados para evaluación: {len(candidatos_base)}")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1")
print("=" * 80)

total_cands = len(candidatos_base)
ops_openssl = 0
secp_evals = 0

hits_cosmic = []
hits_salphaseion = []
hits_p32 = []
secp_hits = []
secp_vistos = set()

def evaluar_secp(buf, origen=""):
    global secp_evals
    if not buf or len(buf) < 32:
        return
    for off in range(0, len(buf) - 31, 32):
        k = buf[off:off+32]
        if k not in secp_vistos:
            secp_vistos.add(k)
            secp_evals += 1
            hit, name = check_secp256k1_privkey(k)
            if hit:
                secp_hits.append({"source": f"{origen}:BE:off{off}", "target": name, "privkey_hex": k.hex()})
                print(f"\n  [$$$ HIT SECP256K1 ON-CHAIN $$$] {name} | {origen} off={off} | privkey={k.hex()}")
        k_le = k[::-1]
        if k_le not in secp_vistos:
            secp_vistos.add(k_le)
            secp_evals += 1
            hit_le, name_le = check_secp256k1_privkey(k_le)
            if hit_le:
                secp_hits.append({"source": f"{origen}:LE:off{off}", "target": name_le, "privkey_hex": k_le.hex()})
                print(f"\n  [$$$ HIT SECP256K1 ON-CHAIN (LE) $$$] {name_le} | {origen} off={off} | privkey={k_le.hex()}")

def expandir_shabef(cand: str):
    b = cand.encode("utf-8")
    h_sha = hashlib.sha256(b).digest()
    h_sha_hex_lower = h_sha.hex().encode("ascii")
    h_sha_hex_upper = h_sha.hex().upper().encode("ascii")
    h_sha_double = hashlib.sha256(hashlib.sha256(b).digest()).hexdigest().encode("ascii")
    h_md5_hex = hashlib.md5(b).hexdigest().encode("ascii")
    
    return [
        (h_sha_hex_lower, "sha256"),
        (h_sha_hex_upper, "sha256"),
        (h_sha, "sha256"),
        (h_sha_double, "sha256"),
        (b, "sha256"),
        (h_md5_hex, "md5"),
        (b, "md5"),
        (h_sha_hex_lower, "md5"),
        (h_sha, "md5"),
        (h_sha_double, "md5")
    ]

target_locks = [
    ("salphaseion", ct_salph),
    ("p32_trailing", ct_p32_trail),
    ("cosmic", ct_cosmic)
]

step_print = max(1, total_cands // 10)

for idx, cand in enumerate(candidatos_base):
    if idx % step_print == 0 or idx == total_cands - 1:
        elapsed = time.time() - t0
        speed = ops_openssl / max(0.001, elapsed)
        pct = (idx + 1) / total_cands * 100
        print(f"  Progreso: {idx + 1}/{total_cands} ({pct:.1f}%) | OpenSSL ops: {ops_openssl} | Vel: {speed:.1f} ops/s | SECP vistos: {len(secp_vistos)}")

    shabef_variants = expandir_shabef(cand)
    for pw_bytes, md in shabef_variants:
        ops_openssl += 1
        
        for lock_name, lock_ct in target_locks:
            res = evaluar_candidato_aes(lock_ct, pw_bytes, md=md)
            if res and res.get("valid_pad") and res.get("racha") >= 16:
                racha = res["racha"]
                pt = res["pt_unpadded"]
                hit_data = {
                    "lock": lock_name,
                    "cand": cand[:60],
                    "pw_bytes_hex": pw_bytes.hex()[:32],
                    "md": md,
                    "racha": racha,
                    "pt_len": len(pt),
                    "pt_preview": pt[:64].hex()
                }
                print(f"\n  [!!! HIT VALID PAD EN {lock_name.upper()} (RACHA={racha}) !!!]")
                print(f"      Cand: {cand[:60]}")
                print(f"      Plaintext preview: {pt[:64]}")
                
                if lock_name == "salphaseion":
                    hits_salphaseion.append(hit_data)
                elif lock_name == "p32_trailing":
                    hits_p32.append(hit_data)
                elif lock_name == "cosmic":
                    hits_cosmic.append(hit_data)
                
                evaluar_secp(pt, f"{lock_name}_pt")

    # Chequeo elíptico en SECP256K1 de candidatos directos
    h_cand = hashlib.sha256(cand.encode("utf-8")).digest()
    evaluar_secp(h_cand, f"sha256_cand:{cand[:12]}")

    if len(cand) == 64:
        try:
            raw_32 = bytes.fromhex(cand)
            evaluar_secp(raw_32, f"hex_cand:{cand[:12]}")
        except ValueError:
            pass

# =============================================================================
# 4. REPORTE Y PERSISTENCIA DE RESULTADOS
# =============================================================================
print("\n" + "=" * 80)
print("4. REPORTE Y PERSISTENCIA DE RESULTADOS")
print("=" * 80)

t_total = time.time() - t0
print(f"  Tiempo total: {t_total:.2f} s")
print(f"  Candidatos base evaluados en OpenSSL: {total_cands}")
print(f"  Operaciones OpenSSL ejecutadas: {ops_openssl}")
print(f"  Evaluaciones elípticas SECP256K1: {len(secp_vistos)}")
print(f"  Hits SalPhaseIon: {len(hits_salphaseion)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

results = {
    "paso": "4.55",
    "descripcion": "Criptoanálisis de Sustitución del Straddling Checkerboard sobre faed (436 Tokens) con la Semilla de 24 Celdas de dbbi",
    "total_candidatos_base": total_cands,
    "total_evaluaciones_openssl": ops_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(t_total, 2)
}

output_path = BASE_DIR / "paso_4_55_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"\nResultados guardados exitosamente en: {output_path}")
