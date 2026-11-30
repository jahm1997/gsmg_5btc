# -*- coding: utf-8 -*-
"""
Paso 4.44: Criptoanálisis Diferencial Seccional 436 <-> 436 (faed vs p32_trail):
Acoplamiento Modular de los Bloques de 64 Tokens (tok_sec_5a, tok_sec_5b) con
las Mitades Base64 de ct_salphaseion.txt, tail_64 y el Desbloqueo de YinYang
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico del isomorfismo seccional biyectivo 436 <-> 436:
      p32_trail: 4 + 149 + 4 + 145 + 4 + 64 + 2 + 64 = 436 bytes
      tokens_faed: 4 + 149 + 4 + 145 + 4 + 64 + 2 + 64 = 436 tokens
  - Control 4: Assert de anatomía de tail_64 (64 chars con DESK en T2)
  - Control 5: Verificación byte a byte de ct_salphaseion.txt (96 bytes, salt 3ab585348552415d)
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
    check_secp256k1_privkey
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

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_trail = base64.b64decode(b"".join(f.read().split()))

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

# Control 3: Isomorfismo seccional biyectivo 436 <-> 436
pt_p32 = res_p32["pt_unpadded"]
p32_trail = pt_p32[1986:]
assert len(p32_trail) == 436

sec_0_cr1 = p32_trail[0:4]
sec_1_vic = p32_trail[4:153]
sec_2_cr2 = p32_trail[153:157]
sec_3_chs = p32_trail[157:302]
sec_4_cr3 = p32_trail[302:306]
sec_5a_b64 = p32_trail[306:370]
sec_5_cr4 = p32_trail[370:372]
sec_5b_b64 = p32_trail[372:436]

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
tok_sec_0 = tokens_faed[0:4]
tok_sec_1 = tokens_faed[4:153]
tok_sec_2 = tokens_faed[153:157]
tok_sec_3 = tokens_faed[157:302]
tok_sec_4 = tokens_faed[302:306]
tok_sec_5a = tokens_faed[306:370]
tok_sec_5_sep = tokens_faed[370:372]
tok_sec_5b = tokens_faed[372:436]

assert tok_sec_0 == ['f', 'a', 'e', 'd']
assert len(tok_sec_1) == 149
assert len(tok_sec_3) == 145
assert len(tok_sec_5a) == 64
assert tok_sec_5_sep == ['c', 'e']
assert len(tok_sec_5b) == 64
print(f"  [CONTROL 3] Isomorfismo seccional biyectivo 436 <-> 436 verificado al 100%")

# Control 4: Anatomía de tail_64
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
assert len(tail_64) == 64
assert "DESK" in tail_64
T1 = tail_64[:32]
T2 = tail_64[32:]
assert len(T1) == 32 and len(T2) == 32
print(f"  [CONTROL 4] tail_64 y bipartición 32+32 con testigo DESK verificados al 100%")

# Control 5: Reconstrucción byte a byte de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS: CRIPTOANÁLISIS DIFERENCIAL DE BLOQUES DE 64
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DIFERENCIAL Y MODULAR DE LOS BLOQUES DE 64")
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

# --- A. Partición Base64 de 64 caracteres ---
B64_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
b64_to_val = {c: i for i, c in enumerate(B64_CHARS)}

salph_b64 = open(BASE_DIR / "ct_salphaseion.txt", "r").read().strip()
p32_b64 = open(BASE_DIR / "ct_p32_trailing.txt", "r").read().strip()

Salph_1 = salph_b64[:64]
Salph_2 = salph_b64[64:]
P32_1 = p32_b64[:64]
P32_2 = p32_b64[64:]

# Familia 1: Diferencias modulares mod 64 y XOR sobre Base64
diff_s1_p1 = "".join(B64_CHARS[(b64_to_val[s] - b64_to_val[p]) % 64] for s, p in zip(Salph_1, P32_1))
diff_p1_s1 = "".join(B64_CHARS[(b64_to_val[p] - b64_to_val[s]) % 64] for s, p in zip(Salph_1, P32_1))
diff_s2_p2 = "".join(B64_CHARS[(b64_to_val[s] - b64_to_val[p]) % 64] for s, p in zip(Salph_2, P32_2))
diff_p2_s2 = "".join(B64_CHARS[(b64_to_val[p] - b64_to_val[s]) % 64] for s, p in zip(Salph_2, P32_2))
xor_s1_p1 = "".join(B64_CHARS[b64_to_val[s] ^ b64_to_val[p]] for s, p in zip(Salph_1, P32_1))
xor_s2_p2 = "".join(B64_CHARS[b64_to_val[s] ^ b64_to_val[p]] for s, p in zip(Salph_2, P32_2))

diff_s1_s2 = "".join(B64_CHARS[(b64_to_val[a] - b64_to_val[b]) % 64] for a, b in zip(Salph_1, Salph_2))
diff_s2_s1 = "".join(B64_CHARS[(b64_to_val[b] - b64_to_val[a]) % 64] for a, b in zip(Salph_1, Salph_2))
xor_s1_s2 = "".join(B64_CHARS[b64_to_val[a] ^ b64_to_val[b]] for a, b in zip(Salph_1, Salph_2))

diff_p1_p2 = "".join(B64_CHARS[(b64_to_val[a] - b64_to_val[b]) % 64] for a, b in zip(P32_1, P32_2))
xor_p1_p2 = "".join(B64_CHARS[b64_to_val[a] ^ b64_to_val[b]] for a, b in zip(P32_1, P32_2))

b64_diff_blocks = [
    ("diff_s1_p1", diff_s1_p1),
    ("diff_p1_s1", diff_p1_s1),
    ("diff_s2_p2", diff_s2_p2),
    ("diff_p2_s2", diff_p2_s2),
    ("xor_s1_p1", xor_s1_p1),
    ("xor_s2_p2", xor_s2_p2),
    ("diff_s1_s2", diff_s1_s2),
    ("diff_s2_s1", diff_s2_s1),
    ("xor_s1_s2", xor_s1_s2),
    ("diff_p1_p2", diff_p1_p2),
    ("xor_p1_p2", xor_p1_p2),
]

for label, blk in b64_diff_blocks:
    add_cand(blk)
    add_cand(blk[:32])
    add_cand(blk[32:])
    add_cand(blk.lower())
    add_cand(blk[:32].lower())
    add_cand(blk[32:].lower())
    # Evaluar SECP en los 32 caracteres ASCII
    evaluar_secp(blk[:32].encode('ascii'), f"{label}_off0")
    evaluar_secp(blk[32:].encode('ascii'), f"{label}_off32")

# Combinaciones concatenadas de 64 caracteres
add_cand(diff_s1_p1[:32] + diff_s2_p2[:32])
add_cand(diff_s1_p1[32:] + diff_s2_p2[32:])
add_cand(xor_s1_p1[:32] + xor_s2_p2[:32])

# --- B. Operaciones sobre Ciphertexts Crudos (80 bytes de AES) ---
s_ct = ct_salph[16:]
p_ct = ct_p32_trail[16:]
assert len(s_ct) == 80 and len(p_ct) == 80

xor_ct_80 = bytes([a ^ b for a, b in zip(s_ct, p_ct)])
diff_sp_80 = bytes([(a - b) % 256 for a, b in zip(s_ct, p_ct)])
diff_ps_80 = bytes([(b - a) % 256 for a, b in zip(s_ct, p_ct)])
sum_sp_80 = bytes([(a + b) % 256 for a, b in zip(s_ct, p_ct)])

raw_diff_blocks = [
    ("xor_ct_80", xor_ct_80),
    ("diff_sp_80", diff_sp_80),
    ("diff_ps_80", diff_ps_80),
    ("sum_sp_80", sum_sp_80)
]

for label, buf in raw_diff_blocks:
    add_cand(buf[:32].hex())
    add_cand(buf[32:64].hex())
    add_cand(buf[16:48].hex())
    add_cand(buf[48:80].hex())
    add_cand(buf[:64].hex())
    # Evaluar en SECP256K1
    evaluar_secp(buf[:32], f"{label}_off0")
    evaluar_secp(buf[16:48], f"{label}_off16")
    evaluar_secp(buf[32:64], f"{label}_off32")
    evaluar_secp(buf[48:80], f"{label}_off48")

# --- C. Encodings y Álgebra de los 64 Tokens de faed con tail_64 ---
# Diccionario de tokens a índice alfabético (0..24) y a coordenadas
row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
tok_to_idx = {t: i for i, t in enumerate(board_order_toks)}

# Coordenadas Straddling (1..6, 8, 71..79, 91..99)
row0_map = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5, 'f': 6, 'h': 8}
def tok_to_strad_val(t):
    if len(t) == 1:
        return row0_map[t]
    elif t[0] == 'g':
        return 70 + "abcdefghi".index(t[1]) + 1
    elif t[0] == 'i':
        return 90 + "abcdefghi".index(t[1]) + 1

tok5a_indices = [tok_to_idx[t] for t in tok_sec_5a]
tok5b_indices = [tok_to_idx[t] for t in tok_sec_5b]
tok5a_strad = [tok_to_strad_val(t) for t in tok_sec_5a]
tok5b_strad = [tok_to_strad_val(t) for t in tok_sec_5b]

tail64_vals = [ord(c) - ord('A') for c in tail_64]

# Operaciones mod 26 entre tail_64 y tok_sec_5
diff_tail_5a = "".join(chr(ord('A') + (t - k) % 26) for t, k in zip(tail64_vals, tok5a_indices))
diff_5a_tail = "".join(chr(ord('A') + (k - t) % 26) for t, k in zip(tail64_vals, tok5a_indices))
sum_tail_5a  = "".join(chr(ord('A') + (t + k) % 26) for t, k in zip(tail64_vals, tok5a_indices))

diff_tail_5b = "".join(chr(ord('A') + (t - k) % 26) for t, k in zip(tail64_vals, tok5b_indices))
diff_5b_tail = "".join(chr(ord('A') + (k - t) % 26) for t, k in zip(tail64_vals, tok5b_indices))
sum_tail_5b  = "".join(chr(ord('A') + (t + k) % 26) for t, k in zip(tail64_vals, tok5b_indices))

diff_5a_5b   = "".join(chr(ord('A') + (a - b) % 26) for a, b in zip(tok5a_indices, tok5b_indices))
diff_5b_5a   = "".join(chr(ord('A') + (b - a) % 26) for a, b in zip(tok5a_indices, tok5b_indices))
sum_5a_5b    = "".join(chr(ord('A') + (a + b) % 26) for a, b in zip(tok5a_indices, tok5b_indices))

tok_diff_blocks = [
    ("diff_tail_5a", diff_tail_5a),
    ("diff_5a_tail", diff_5a_tail),
    ("sum_tail_5a", sum_tail_5a),
    ("diff_tail_5b", diff_tail_5b),
    ("diff_5b_tail", diff_5b_tail),
    ("sum_tail_5b", sum_tail_5b),
    ("diff_5a_5b", diff_5a_5b),
    ("diff_5b_5a", diff_5b_5a),
    ("sum_5a_5b", sum_5a_5b),
]

for label, blk in tok_diff_blocks:
    add_cand(blk)
    add_cand(blk[:32])
    add_cand(blk[32:])
    add_cand(blk.lower())
    add_cand(blk[:32].lower())
    add_cand(blk[32:].lower())
    evaluar_secp(blk[:32].encode('ascii'), f"{label}_off0")
    evaluar_secp(blk[32:].encode('ascii'), f"{label}_off32")

# Operaciones con los valores Straddling mod 26 y mod 64
strad_diff_5a = "".join(B64_CHARS[(s) % 64] for s in tok5a_strad)
strad_diff_5b = "".join(B64_CHARS[(s) % 64] for s in tok5b_strad)
add_cand(strad_diff_5a)
add_cand(strad_diff_5b)
add_cand(strad_diff_5a[:32] + strad_diff_5b[:32])

# --- D. Modulación con Operadores y Directivas de Terminal ---
directivas_clave = [
    "", "\n", "enter", "yinyang", "salvation", "thispassword",
    "ourfirsthintisyourlastcommand", "anstoo", "shabef", "causality",
    "ciaobellao", "fubcdora", "desk", "youwon", "479484",
    "6108766549978798108108736759668"
]

bloques_destacados = [
    diff_s1_p1, diff_s2_p2, xor_s1_p1, xor_s2_p2,
    diff_s1_s2, xor_s1_s2,
    diff_tail_5a, diff_tail_5b, diff_5a_5b,
    T1, T2, tail_64
]

for blk in bloques_destacados:
    for sub in [blk, blk[:32], blk[32:], blk[:16], blk[16:32], blk[32:48], blk[48:]]:
        if not sub:
            continue
        for d in directivas_clave:
            add_cand(f"{sub}{d}")
            add_cand(f"{d}{sub}")
            add_cand(f"{sub}_{d}")
            add_cand(f"{d}_{sub}")
            if d:
                add_cand(f"{sub} {d}")
                add_cand(f"{d} {sub}")

print(f"  Total de candidatos base consolidados para evaluación: {len(candidatos_base)}")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA EN OPENSSL EVP (shabef) Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1")
print("=" * 80)

hits_salph = []
hits_p32 = []
hits_cosmic = []
total_evaluaciones_openssl = 0

lista_candidatos = sorted(list(candidatos_base))
n_cands = len(lista_candidatos)

for i, cand in enumerate(lista_candidatos):
    c_bytes = cand.encode("utf-8", errors="ignore")
    
    # Derivaciones de digest bajo la Ley Universal shabef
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
            
            # 1. Probar en ct_salphaseion (96B)
            res = evaluar_candidato_aes(ct_salph, p_bytes, md=md)
            if res and res["valid_pad"] and res["racha"] >= 16:
                hits_salph.append((cand, p_bytes, md, res["racha"], res["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT SALPHASEION!!!] cand='{cand[:30]}' md={md} racha={res['racha']}")
                print(f"    Plaintext: {res['pt_unpadded']}")
            
            # 2. Probar en ct_p32_trailing (96B)
            res_trail = evaluar_candidato_aes(ct_p32_trail, p_bytes, md=md)
            if res_trail and res_trail["valid_pad"] and res_trail["racha"] >= 16:
                hits_p32.append((cand, p_bytes, md, res_trail["racha"], res_trail["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT P32_TRAILING!!!] cand='{cand[:30]}' md={md} racha={res_trail['racha']}")
                print(f"    Plaintext: {res_trail['pt_unpadded']}")
            
            # Evaluar SECP en los 64 bytes planos de p32_trailing si descifra
            if res_trail and res_trail["pt_padded"]:
                evaluar_secp(res_trail["pt_padded"][:32], f"pt_p32_off0:{cand[:12]}")
                if len(res_trail["pt_padded"]) >= 64:
                    evaluar_secp(res_trail["pt_padded"][32:64], f"pt_p32_off32:{cand[:12]}")
            
            # 3. Probar en ct_cosmic (1344B)
            res_cosm = evaluar_candidato_aes(ct_cosmic, p_bytes, md=md)
            if res_cosm and res_cosm["valid_pad"] and res_cosm["racha"] >= 20:
                hits_cosmic.append((cand, p_bytes, md, res_cosm["racha"], res_cosm["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT COSMIC VAULT!!!] cand='{cand[:30]}' md={md} racha={res_cosm['racha']}")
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
print(f"  Hits SalPhaseIon: {len(hits_salph)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

resultado_final = {
    "paso": "4.44",
    "descripcion": "Criptoanálisis Diferencial Seccional 436 <-> 436 (faed vs p32_trail) y Acoplamiento de Bloques de 64",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_evaluaciones_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": [h[0] for h in hits_salph],
    "detalle_hits_p32": [h[0] for h in hits_p32],
    "detalle_hits_cosmic": [h[0] for h in hits_cosmic],
    "tiempo_segundos": round(t_total, 2)
}

with open(BASE_DIR / "paso_4_44_results.json", "w", encoding="utf-8") as f:
    json.dump(resultado_final, f, indent=2)

print(f"\nResultados guardados exitosamente en: {BASE_DIR / 'paso_4_44_results.json'}")
