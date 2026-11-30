# -*- coding: utf-8 -*-
"""
Paso 4.46: Criptoanálisis de Correlación Seccional Directa 149 <-> 149 y 145 <-> 145 (faed vs p32_trail):
Mapeo Biyectivo de Símbolos, One-Time Pad de Sustitución del Poema de Ajedrez, y Derivación de Claves para Gate 1 y Gate 2
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Decodificación canónica exacta de M91 a partir de VIC149 (91 chars)
  - Control 4: Isomorfismo seccional biyectivo 436 <-> 436 (p32_trail vs tokens_faed)
  - Control 5: Verificación byte a byte de ct_p32_trailing.txt y ct_salphaseion.txt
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
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447 and res_p32.get("valid_pad")
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, padding válido")

# Desempaquetado analítico de p32_trail (436 bytes)
p32_trail_bytes = res_p32["pt_unpadded"][1986:]
assert len(p32_trail_bytes) == 436

sec_0_p32 = p32_trail_bytes[0:4]       # b"\r\n\r\n"
sec_1_p32 = p32_trail_bytes[4:153]     # 149 bytes (VIC digits)
sec_2_p32 = p32_trail_bytes[153:157]   # b"\r\n\r\n"
sec_3_p32 = p32_trail_bytes[157:302]   # 145 bytes (Chess Verse)
sec_4_p32 = p32_trail_bytes[302:306]   # b"\r\n\r\n"
sec_5a_p32 = p32_trail_bytes[306:370]  # 64 bytes (Base64 Part 1)
sec_5_sep = p32_trail_bytes[370:372]   # b"\r\n"
sec_5b_p32 = p32_trail_bytes[372:436]  # 64 bytes (Base64 Part 2)

assert sec_0_p32 == b"\r\n\r\n"
assert len(sec_1_p32) == 149
assert sec_2_p32 == b"\r\n\r\n"
assert len(sec_3_p32) == 145
assert sec_4_p32 == b"\r\n\r\n"
assert len(sec_5a_p32) == 64
assert sec_5_sep == b"\r\n"
assert len(sec_5b_p32) == 64

# Control 3: Decodificación canónica exacta de M91 a partir de sec_1_p32
vic_table_32 = {
    '0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A',
    '10':'.','11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
    '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W',
}
vic_149_str = sec_1_p32.decode("ascii")
m91_decoded = []
i_vic = 0
while i_vic < len(vic_149_str):
    d = vic_149_str[i_vic]
    if d in ('1', '4'):
        d2 = vic_149_str[i_vic:i_vic+2]
        m91_decoded.append(vic_table_32.get(d2, '?'))
        i_vic += 2
    else:
        m91_decoded.append(vic_table_32.get(d, '?'))
        i_vic += 1
M91 = "".join(m91_decoded)
assert len(M91) == 91
assert M91 == "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
print(f"  [CONTROL 3] Decodificación canónica de M91 verificada al 100% (len=91 chars)")

# Control 4: Isomorfismo seccional biyectivo 436 <-> 436 con tokens_faed
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

faed = soup_data["faed"]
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
tok_sec_0 = tokens_faed[0:4]       # ['f', 'a', 'e', 'd']
tok_sec_1 = tokens_faed[4:153]     # 149 tokens
tok_sec_2 = tokens_faed[153:157]   # ['ic', 'e', 'b', 'gb']
tok_sec_3 = tokens_faed[157:302]   # 145 tokens
tok_sec_4 = tokens_faed[302:306]   # ['a', 'h', 'ig', 'ig']
tok_sec_5a = tokens_faed[306:370]  # 64 tokens
tok_sec_5_sep = tokens_faed[370:372] # ['c', 'e']
tok_sec_5b = tokens_faed[372:436]  # 64 tokens

assert tok_sec_0 == ['f', 'a', 'e', 'd']
assert len(tok_sec_1) == 149
assert len(tok_sec_3) == 145
assert len(tok_sec_5a) == 64
assert tok_sec_5_sep == ['c', 'e']
assert len(tok_sec_5b) == 64

# Verificar que tok_sec_0 - \r\n\r\n mod 26 da 'sqrt'
sqrt_check = ''.join(chr(ord('a') + ((ord(t[0]) - ord('a')) - p) % 26) for t, p in zip(tok_sec_0, [13, 10, 13, 10]))
assert sqrt_check == "sqrt"
print(f"  [CONTROL 4] Isomorfismo seccional 436 <-> 436 y testigo 'sqrt' verificados al 100%")

# Control 5: Reconstrucción byte a byte de candados
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__"
assert len(ct_salph) == 96 and ct_salph[:8] == b"Salted__"
assert ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_p32_trailing (salt b45a5e3d...) y ct_salphaseion (salt 3ab58534...) verificados")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS: CORRELACIÓN SECCIONAL Y KEYSTREAMS
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE CLAVES Y EXTRACCIÓN DE KEYSTREAMS")
print("=" * 80)

candidatos_base = set()
secp_vistos = set()
secp_hits = []

def add_cand(c):
    if c is None:
        return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

def evaluar_secp(buf, origen=""):
    if not buf or len(buf) < 32:
        return
    for off in range(0, len(buf) - 31, 32):
        k = buf[off:off+32]
        if k not in secp_vistos:
            secp_vistos.add(k)
            hit, name = check_secp256k1_privkey(k)
            if hit:
                secp_hits.append((name, k.hex(), f"{origen}:BE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO!!!] {name} | {origen} off={off} | privkey={k.hex()}")
        k_le = k[::-1]
        if k_le not in secp_vistos:
            secp_vistos.add(k_le)
            hit_le, name_le = check_secp256k1_privkey(k_le)
            if hit_le:
                secp_hits.append((name_le, k_le.hex(), f"{origen}:LE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO (LE)!!!] {name_le} | {origen} off={off} | privkey={k_le.hex()}")

# --- Funciones de Transformación de Tokens ---
unique_toks = sorted(list(set(tokens_faed)))
tok_to_idx = {t: i for i, t in enumerate(unique_toks)}

def tok_b9(t):
    v = 0
    for char in t:
        v = v * 9 + (ord(char) - ord('a'))
    return v

# --- A. Correlación de Sección 3 (145 tokens vs 145 chars Chess Verse) ---
chess_verse_str = sec_3_p32.decode("ascii")
assert len(chess_verse_str) == 145

# Keystreams entre tok_sec_3 y chess_verse_str
# Modo 1: Base 9 mod 26
ks3_sub_b9 = [(tok_b9(t) - ord(c)) % 26 for t, c in zip(tok_sec_3, chess_verse_str)]
ks3_rev_b9 = [(ord(c) - tok_b9(t)) % 26 for t, c in zip(tok_sec_3, chess_verse_str)]
ks3_add_b9 = [(tok_b9(t) + ord(c)) % 26 for t, c in zip(tok_sec_3, chess_verse_str)]

# Modo 2: Token Index mod 26
ks3_sub_idx = [(tok_to_idx[t] - ord(c)) % 26 for t, c in zip(tok_sec_3, chess_verse_str)]
ks3_rev_idx = [(ord(c) - tok_to_idx[t]) % 26 for t, c in zip(tok_sec_3, chess_verse_str)]

# Modo 3: Primer Carácter mod 26
ks3_sub_c1 = [((ord(t[0]) - ord('a')) - ord(c)) % 26 for t, c in zip(tok_sec_3, chess_verse_str)]
ks3_rev_c1 = [(ord(c) - (ord(t[0]) - ord('a'))) % 26 for t, c in zip(tok_sec_3, chess_verse_str)]

for ks, label in [
    (ks3_sub_b9, "ks3_sub_b9"),
    (ks3_rev_b9, "ks3_rev_b9"),
    (ks3_add_b9, "ks3_add_b9"),
    (ks3_sub_idx, "ks3_sub_idx"),
    (ks3_rev_idx, "ks3_rev_idx"),
    (ks3_sub_c1, "ks3_sub_c1"),
    (ks3_rev_c1, "ks3_rev_c1"),
]:
    # Formar cadena ASCII
    ks_str_lower = "".join(chr(ord('a') + v) for v in ks)
    ks_str_upper = "".join(chr(ord('A') + v) for v in ks)
    add_cand(ks_str_lower)
    add_cand(ks_str_upper)
    # Ventanas de 32 y 64 caracteres
    for w in [32, 64]:
        for off in range(0, len(ks_str_lower) - w + 1, 16):
            add_cand(ks_str_lower[off:off+w])
            add_cand(ks_str_upper[off:off+w])

# --- B. Correlación de Sección 1 (149 tokens vs 149 dígitos de VIC) ---
vic_digits = [int(d) for d in vic_149_str]
assert len(vic_digits) == 149

ks1_sub_b9 = [(tok_b9(t) - d) % 26 for t, d in zip(tok_sec_1, vic_digits)]
ks1_rev_b9 = [(d - tok_b9(t)) % 26 for t, d in zip(tok_sec_1, vic_digits)]
ks1_add_b9 = [(tok_b9(t) + d) % 26 for t, d in zip(tok_sec_1, vic_digits)]
ks1_mod10 = [(tok_b9(t) - d) % 10 for t, d in zip(tok_sec_1, vic_digits)]

for ks, label in [
    (ks1_sub_b9, "ks1_sub_b9"),
    (ks1_rev_b9, "ks1_rev_b9"),
    (ks1_add_b9, "ks1_add_b9"),
]:
    ks_str_lower = "".join(chr(ord('a') + v) for v in ks)
    ks_str_upper = "".join(chr(ord('A') + v) for v in ks)
    add_cand(ks_str_lower)
    add_cand(ks_str_upper)
    for w in [32, 64]:
        for off in range(0, len(ks_str_lower) - w + 1, 16):
            add_cand(ks_str_lower[off:off+w])
            add_cand(ks_str_upper[off:off+w])

# Probar si ks1_mod10 es decodificable con el tablero VIC
ks1_vic_digits = "".join(str(d) for d in ks1_mod10)
ks1_vic_decoded = []
i_v = 0
while i_v < len(ks1_vic_digits):
    d = ks1_vic_digits[i_v]
    if d in ('1', '4'):
        d2 = ks1_vic_digits[i_v:i_v+2]
        ks1_vic_decoded.append(vic_table_32.get(d2, ''))
        i_v += 2
    else:
        ks1_vic_decoded.append(vic_table_32.get(d, ''))
        i_v += 1
ks1_vic_text = "".join(ks1_vic_decoded)
if ks1_vic_text:
    add_cand(ks1_vic_text)
    add_cand(ks1_vic_text.lower())

# --- C. Aplicación de los Keystreams sobre Sección 5 (64 + 64 tokens) ---
# Extraer valores numéricos de tok_sec_5a y tok_sec_5b
tok5a_vals = [tok_b9(t) for t in tok_sec_5a]
tok5b_vals = [tok_b9(t) for t in tok_sec_5b]

# Aplicar los primeros 64 valores de ks3_sub_b9 y ks1_sub_b9
for ks, ks_name in [(ks3_sub_b9, "ks3"), (ks1_sub_b9, "ks1")]:
    ks_64a = ks[:64]
    ks_64b = ks[64:128] if len(ks) >= 128 else ks[:64]
    
    # tok5 - ks
    dec5a_sub = "".join(chr(ord('a') + (t - k) % 26) for t, k in zip(tok5a_vals, ks_64a))
    dec5b_sub = "".join(chr(ord('a') + (t - k) % 26) for t, k in zip(tok5b_vals, ks_64b))
    # tok5 + ks
    dec5a_add = "".join(chr(ord('a') + (t + k) % 26) for t, k in zip(tok5a_vals, ks_64a))
    dec5b_add = "".join(chr(ord('a') + (t + k) % 26) for t, k in zip(tok5b_vals, ks_64b))
    # ks - tok5
    dec5a_rev = "".join(chr(ord('a') + (k - t) % 26) for t, k in zip(tok5a_vals, ks_64a))
    dec5b_rev = "".join(chr(ord('a') + (k - t) % 26) for t, k in zip(tok5b_vals, ks_64b))
    
    for c_5 in [
        dec5a_sub, dec5b_sub, dec5a_sub + dec5b_sub,
        dec5a_add, dec5b_add, dec5a_add + dec5b_add,
        dec5a_rev, dec5b_rev, dec5a_rev + dec5b_rev
    ]:
        add_cand(c_5)
        add_cand(c_5.upper())
        add_cand(c_5[:32])
        add_cand(c_5[32:])

# --- D. Correlación de tail_64 (con YOUWON y DESK) con los Bloques de 64 ---
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
t64_vals = [ord(c) - ord('A') for c in tail_64]

diff_t64_5a = "".join(chr(ord('a') + (t - k) % 26) for t, k in zip(t64_vals, tok5a_vals))
diff_t64_5b = "".join(chr(ord('a') + (t - k) % 26) for t, k in zip(t64_vals, tok5b_vals))
sum_t64_5a  = "".join(chr(ord('a') + (t + k) % 26) for t, k in zip(t64_vals, tok5a_vals))
sum_t64_5b  = "".join(chr(ord('a') + (t + k) % 26) for t, k in zip(t64_vals, tok5b_vals))

for c_t in [diff_t64_5a, diff_t64_5b, sum_t64_5a, sum_t64_5b]:
    add_cand(c_t)
    add_cand(c_t.upper())
    add_cand(c_t[:32])
    add_cand(c_t[32:])

# --- E. Criptoanálisis de Separadores y Testigo SQRT ---
# tok_sec_0 - \r\n\r\n = sqrt
# tok_sec_2 - \r\n\r\n = vuow / juot
# tok_sec_4 - \r\n\r\n = nxvy / nxnq
# tok_sec_5_sep - \r\n = pu
sqrt_tokens = [
    "sqrt",
    "SQRT",
    "sqrt104",
    "sqrt436",
    "sqrt91",
    "sqrt_yinyang",
    "sqrt_salvation",
    "sqrt_desk",
    "sqrt_civ",
    "sqrtjuot",
    "sqrtnxnq",
    "sqrtpu",
    "sqrtjuotnxnqpu",
    "sqrt_juot_nxnq_pu"
]
for sq in sqrt_tokens:
    add_cand(sq)
    add_cand(sq.lower())
    add_cand(sq.upper())

# Modulación cruzada de candidatos clave con directivas de terminal
directivas = [
    "enter", "thispassword", "ourfirsthintisyourlastcommand",
    "anstoo", "ciaobellao", "yinyang", "salvation", "479484",
    "6108766549978798108108736759668", "causality", "DESK", "CIV"
]
for d in directivas:
    add_cand(f"sqrt{d}")
    add_cand(f"{d}sqrt")
    add_cand(f"youwon{d}")
    add_cand(f"{d}youwon")

print(f"  Total de candidatos base consolidados para evaluación: {len(candidatos_base)}")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA EN OPENSSL EVP (shabef) Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1")
print("=" * 80)

hits_p32 = []
hits_salph = []
hits_cosmic = []
total_evaluaciones_openssl = 0

lista_candidatos = sorted(list(candidatos_base))
n_cands = len(lista_candidatos)

for i, cand in enumerate(lista_candidatos):
    c_bytes = cand.encode("utf-8", errors="ignore")
    
    # Derivaciones bajo la Ley Universal shabef
    h_sha_lower = hashlib.sha256(c_bytes).hexdigest().encode("ascii")
    h_sha_upper = hashlib.sha256(c_bytes).hexdigest().upper().encode("ascii")
    h_sha_raw = hashlib.sha256(c_bytes).digest()
    h_sha_double = hashlib.sha256(hashlib.sha256(c_bytes).digest()).hexdigest().encode("ascii")
    
    variantes_pass = [
        c_bytes,
        h_sha_lower,
        h_sha_upper,
        h_sha_raw,
        h_sha_double
    ]
    
    # Evaluar SECP en los digests de 32 bytes
    evaluar_secp(h_sha_raw, f"sha256_raw:{cand[:16]}")
    
    for p_bytes in variantes_pass:
        for md in ["sha256", "md5"]:
            total_evaluaciones_openssl += 1
            
            # 1. Probar en ct_p32_trailing (96B) [GATE 1]
            res_trail = evaluar_candidato_aes(ct_p32_trail, p_bytes, md=md)
            if res_trail and res_trail["valid_pad"] and res_trail["racha"] >= 16:
                hits_p32.append((cand, p_bytes, md, res_trail["racha"], res_trail["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT P32_TRAILING ENCONTRADO!!!] cand='{cand[:30]}' md={md} racha={res_trail['racha']}")
                print(f"    Plaintext (64B): {res_trail['pt_unpadded']}")
            
            # Evaluar SECP en plaintext descifrado de p32_trailing
            if res_trail and res_trail["pt_padded"]:
                evaluar_secp(res_trail["pt_padded"][:32], f"pt_p32_off0:{cand[:12]}")
                if len(res_trail["pt_padded"]) >= 64:
                    evaluar_secp(res_trail["pt_padded"][32:64], f"pt_p32_off32:{cand[:12]}")
            
            # 2. Probar en ct_salphaseion (96B) [GATE 2]
            res_salph = evaluar_candidato_aes(ct_salph, p_bytes, md=md)
            if res_salph and res_salph["valid_pad"] and res_salph["racha"] >= 16:
                hits_salph.append((cand, p_bytes, md, res_salph["racha"], res_salph["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT SALPHASEION ENCONTRADO!!!] cand='{cand[:30]}' md={md} racha={res_salph['racha']}")
                print(f"    Plaintext (64B): {res_salph['pt_unpadded']}")
            
            # 3. Probar en ct_cosmic (1344B) [GATE 4]
            res_cosm = evaluar_candidato_aes(ct_cosmic, p_bytes, md=md)
            if res_cosm and res_cosm["valid_pad"] and res_cosm["racha"] >= 20:
                hits_cosmic.append((cand, p_bytes, md, res_cosm["racha"], res_cosm["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT COSMIC VAULT ENCONTRADO!!!] cand='{cand[:30]}' md={md} racha={res_cosm['racha']}")
                print(f"    Plaintext: {res_cosm['pt_unpadded'][:80]}")

    if (i + 1) % 500 == 0 or (i + 1) == n_cands:
        elapsed = time.time() - t0
        rate = total_evaluaciones_openssl / elapsed if elapsed > 0 else 0
        print(f"  Progreso: {i+1}/{n_cands} ({((i+1)/n_cands)*100:.1f}%) | OpenSSL ops: {total_evaluaciones_openssl} | Vel: {rate:.1f} ops/s | SECP vistos: {len(secp_vistos)}")

t_total = time.time() - t0

# =============================================================================
# 4. REPORTE Y PERSISTENCIA DE RESULTADOS
# =============================================================================
print("\n" + "=" * 80)
print("4. REPORTE Y PERSISTENCIA DE RESULTADOS")
print("=" * 80)
print(f"  Tiempo total: {t_total:.2f} s")
print(f"  Candidatos base evaluados en OpenSSL: {len(candidatos_base)}")
print(f"  Operaciones OpenSSL ejecutadas: {total_evaluaciones_openssl}")
print(f"  Evaluaciones elípticas SECP256K1: {len(secp_vistos)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits SalPhaseIon: {len(hits_salph)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

resultado_final = {
    "paso": "4.46",
    "descripcion": "Criptoanálisis de Correlación Seccional Directa 149 <-> 149 y 145 <-> 145 (faed vs p32_trail)",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_evaluaciones_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_p32": len(hits_p32),
    "hits_salphaseion": len(hits_salph),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_p32": [h[0] for h in hits_p32],
    "detalle_hits_salphaseion": [h[0] for h in hits_salph],
    "detalle_hits_cosmic": [h[0] for h in hits_cosmic],
    "tiempo_segundos": round(t_total, 2)
}

with open(BASE_DIR / "paso_4_46_results.json", "w", encoding="utf-8") as f:
    json.dump(resultado_final, f, indent=2)

print(f"\nResultados guardados exitosamente en: {BASE_DIR / 'paso_4_46_results.json'}")
