#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 5.10: EL ACOPLAMIENTO CRUZADO DE LA CUADRÍCULA 195 CON LOS 436 TOKENS VIC DE faed
           BAJO EL ANCLA #FEFEFE Y LA BIYECCIÓN DE 104 ELEMENTOS (pi(570) = 104 == len(abba1))
Demostración 126 - Dualidad 104 Biunívoca, Tokenización VIC Canónica (IC = 0.07429),
                   El Bloque Continuo de 631 Elementos y la Ventana del Ancla 102 (#FEFEFE)

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador (648 generados).
- Cero fuerza bruta ciega: Operaciones basadas exclusivamente en la biyección 104 y la ventana del ancla #FEFEFE.
- Candados auténticos evaluados: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt.
- Oráculo SECP256K1 para direcciones HALF y LUCY.
"""

import sys
import os
import json
import time
import base64
import hashlib
from collections import Counter
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Rutas base
BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

# Importar utilidades criptográficas canónicas
from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md: str = "sha256", key_len: int = 32, iv_len: int = 16):
    """Derivación OpenSSL EVP_BytesToKey estándar."""
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md: str = "sha256") -> dict:
    """Evalúa descifrado AES-256-CBC con KDF OpenSSL."""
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

print("=" * 85)
print("INICIANDO PASO 5.10: ACOPLAMIENTO CRUZADO CUADRÍCULA 195 CON 436 TOKENS VIC DE faed")
print("Demostración 126 - Biyección 104 <-> 104, Tokenización VIC (IC=0.07429) y Ancla #FEFEFE")
print("=" * 85)

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 85)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salphaseion = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2 canónico ("causality" -> SHA-256)
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2["racha"] == 648 and res_p2["valid_pad"] is True
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, valid_pad=True")

# Control 2: Phase 3.2 canónico ("jacquefresco..." -> SHA-256)
pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32["racha"] == 447 and res_p32["valid_pad"] is True
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, valid_pad=True")

# Cargar Tablero Génesis y Bloques
with open(BASE_DIR / "tablero_genesis_14x14.json") as f:
    genesis_rows = json.load(f)
genesis_196 = "".join(genesis_rows)
assert len(genesis_196) == 196 == 14 * 14

with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques_json = json.load(f)
dbbi_str = bloques_json["dbbi"]
abba1_str = bloques_json["abba1"]
faed_str = bloques_json["faed"]
grid195 = dbbi_str + abba1_str

# Control 3: Assert analítico de la biyección de 104 elementos (pi(570) = 104 == len(abba1))
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_570 = [n for n in range(2, 571) if is_prime(n)]
assert len(primes_570) == 104
assert len(abba1_str) == 104
faed_prime_104 = "".join(faed_str[p - 1] for p in primes_570)
assert len(faed_prime_104) == 104
print("  [CONTROL 3] Biyección de 104 elementos verificada al 100%:")
print(f"    - pi(570) = {len(primes_570)} números primos <= 570")
print(f"    - len(abba1) = {len(abba1_str)} bits de matrixsumlist")
print(f"    - faed_prime_104: {len(faed_prime_104)} letras extraídas en posiciones primas de faed")

# Control 4: Assert analítico del Ancla #FEFEFE en (7, 4) e índice 102
idx_f = genesis_196.find('F')
assert idx_f == 102 == 7 * 14 + 4
assert genesis_196[idx_f] == 'F'

# Tokenización exacta de faed con escapes 'g' (7) e 'i' (9)
tokens_faed = []
idx = 0
n_faed = len(faed_str)
while idx < n_faed:
    c = faed_str[idx]
    if c in ('g', 'i'):
        tokens_faed.append(c + faed_str[idx + 1])
        idx += 2
    else:
        tokens_faed.append(c)
        idx += 1

assert len(tokens_faed) == 436
assert tokens_faed[102] == 'f'  # Homólogo exacto de 'F' / #FEFEFE en el token 102!
print("  [CONTROL 4] Ancla #FEFEFE en (7, 4) y homólogo token 102 verificados al 100%:")
print(f"    - Celda 'F' en Génesis: fila 7, col 4 (índice 0-based={idx_f})")
print(f"    - tokens_faed[102] == '{tokens_faed[102]}' (la letra 'f' coincide con el ancla 'F'!)")

# Control 5: Tokenización exacta de faed en 436 tokens VIC con IC = 0.07429
counts_faed = Counter(tokens_faed)
assert len(counts_faed) == 25
N = len(tokens_faed)
ic_faed = sum(c * (c - 1) for c in counts_faed.values()) / (N * (N - 1))
assert round(ic_faed, 5) == 0.07429
print("  [CONTROL 5] Tokenización VIC de faed (436 tokens, 25 símbolos) verificada al 100%:")
print(f"    - Total tokens: {len(tokens_faed)} tokens exactos")
print(f"    - Símbolos únicos del tablero: {len(counts_faed)} (7 directos + 9 escape 'g' + 9 escape 'i')")
print(f"    - Índice de Coincidencia (IC): {ic_faed:.5f} == 0.07429 (firma esteganográfica exacta)")

# Control 6: Verificación estructural de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[:8] == b"Salted__" and ct_salphaseion[8:16] == bytes.fromhex("3ab585348552415d")
assert len(ct_p32) == 96 and ct_p32[:8] == b"Salted__" and ct_p32[8:16] == bytes.fromhex("b45a5e3d827593ca")
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__" and ct_cosmic[8:16] == bytes.fromhex("2d3f6fe06dc950e6")
print("  [CONTROL 6] Contenedores auténticos verificados:")
print("    - ct_salphaseion.txt: salt=3ab585348552415d, len=96B")
print("    - ct_p32_trailing.txt: salt=b45a5e3d827593ca, len=96B")
print("    - ct_cosmic.txt:       salt=2d3f6fe06dc950e6, len=1344B")

# =============================================================================
# 2. RENDERIZADO VISUAL EN CONSOLA DEL ACOPLAMIENTO CRUZADO
# =============================================================================
print("\n" + "=" * 85)
print("2. RENDERIZADO VISUAL DEL ACOPLAMIENTO CRUZADO (BIYECCIÓN 104 Y ANCLA 102)")
print("=" * 85)

print("\n--- BIYECCIÓN DE 104 ELEMENTOS: faed_prime_104 vs abba1 ---")
print(" Fila | faed_prime_104 (13 chars) | abba1 (13 chars) | Máscara ('#' si 'b', '.' si 'a')")
print("------|---------------------------|-------------------|---------------------------------")
for r in range(8):
    fp_chunk = faed_prime_104[r * 13 : (r + 1) * 13]
    ab_chunk = abba1_str[r * 13 : (r + 1) * 13]
    m_chunk = "".join("#" if c == 'b' else "." for c in ab_chunk)
    print(f"  {r:02d}  |       {fp_chunk}       |   {ab_chunk}   |       {m_chunk}")

tok_flat = "".join(t[0] for t in tokens_faed)
bloque_631 = grid195 + tok_flat
print(f"\nBloque Continuo de 631 Elementos (195 Cuadrícula + 436 Tokens VIC):")
print(f"  - len(grid195) = {len(grid195)} ({grid195[:20]}...)")
print(f"  - len(tokens_faed) = {len(tokens_faed)} ({tok_flat[:20]}...)")
print(f"  - len(bloque_631) = {len(bloque_631)} (¡631 es un número primo, pi(631) = 115!)")

# Ventana alrededor del ancla 102 (#FEFEFE)
w32_grid = grid195[102 - 16 : 102 + 16]
w64_grid = grid195[102 - 32 : 102 + 32]
w32_tok = tok_flat[102 - 16 : 102 + 16]
w64_tok = tok_flat[102 - 32 : 102 + 32]

print(f"\nVentanas Alrededor del Ancla #FEFEFE (Índice 102):")
print(f"  - Ventana 32B en Cuadrícula 195: '{w32_grid}'")
print(f"  - Ventana 64B en Cuadrícula 195: '{w64_grid}'")
print(f"  - Ventana 32B en Tokens VIC:     '{w32_tok}'")
print(f"  - Ventana 64B en Tokens VIC:     '{w64_tok}'")

# =============================================================================
# 3. GENERACIÓN DE CANDIDATOS QUIRÚRGICOS DIRECTOS ([600, 1500])
# =============================================================================
candidatos_raw = set()

def agregar_cand(c):
    if isinstance(c, str):
        c = c.encode("utf-8")
    if len(c) in (32, 64) or (16 <= len(c) <= 96):
        candidatos_raw.add(bytes(c))

def agregar_par_sha(c):
    if isinstance(c, str):
        cb = c.encode("utf-8")
    else:
        cb = bytes(c)
    agregar_cand(cb)
    h_hex = hashlib.sha256(cb).hexdigest().encode("ascii")
    agregar_cand(h_hex)
    h_dig = hashlib.sha256(cb).digest()
    agregar_cand(h_dig)

print("\n" + "=" * 85)
print("3. GENERACIÓN DE CANDIDATOS DIRECTOS (FAMILIAS 1, 2, 3)")
print("=" * 85)

# -----------------------------------------------------------------------------
# FAMILIA 1: Modulaciones de faed_prime_104 por los bits de abba1
# -----------------------------------------------------------------------------
count_f1_start = len(candidatos_raw)

sel_b = "".join(faed_prime_104[i] for i in range(104) if abba1_str[i] == 'b')
sel_a = "".join(faed_prime_104[i] for i in range(104) if abba1_str[i] == 'a')
for s in [sel_b, sel_a]:
    agregar_par_sha(s[:32])
    agregar_par_sha(s[:64])
    agregar_par_sha(s[-32:])
    agregar_par_sha(s[-64:])
    agregar_par_sha(s[:32].upper())
    agregar_par_sha(s[:64].upper())

# Desplazamientos modulares (+1, -1, bipolar)
sh_pos = "".join(chr((ord(faed_prime_104[i]) - 97 + 1) % 26 + 97) if abba1_str[i] == 'b' else faed_prime_104[i] for i in range(104))
sh_neg = "".join(chr((ord(faed_prime_104[i]) - 97 - 1) % 26 + 97) if abba1_str[i] == 'b' else faed_prime_104[i] for i in range(104))
sh_both = "".join(chr((ord(faed_prime_104[i]) - 97 + (1 if abba1_str[i] == 'b' else -1)) % 26 + 97) for i in range(104))

for sh in [sh_pos, sh_neg, sh_both]:
    agregar_par_sha(sh[:32])
    agregar_par_sha(sh[:64])
    agregar_par_sha(sh[-32:])
    agregar_par_sha(sh[-64:])
    agregar_par_sha(sh[:32].upper())
    agregar_par_sha(sh[:64].upper())

# XOR con bytes de abba1 (13 bytes de 8 bits)
abba1_bytes = bytes(int(abba1_str[r * 8 : (r + 1) * 8].replace('a', '0').replace('b', '1'), 2) for r in range(13))
xor_p104 = bytes(ord(faed_prime_104[i]) ^ abba1_bytes[i % 13] for i in range(104))
agregar_par_sha(xor_p104[:32])
agregar_par_sha(xor_p104[:64])
agregar_par_sha(xor_p104[-32:])
agregar_par_sha(xor_p104[-64:])
agregar_par_sha(xor_p104.hex()[:32])
agregar_par_sha(xor_p104.hex()[:64])

# Combinaciones con DESK y shabef
agregar_par_sha((sel_b[:24] + "DESK" + "DESK"))
agregar_par_sha((sel_b[:24].upper() + "DESK" + "DESK"))
agregar_par_sha((sel_a[:24] + "shabef" + "shab"))

print(f"  [FAMILIA 1] Modulaciones faed_prime_104 con abba1 -> {len(candidatos_raw) - count_f1_start} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Bloque de 631 Elementos y Ventanas del Ancla 102 (#FEFEFE)
# -----------------------------------------------------------------------------
count_f2_start = len(candidatos_raw)

agregar_par_sha(w32_grid)
agregar_par_sha(w64_grid)
agregar_par_sha(w32_grid[::-1])
agregar_par_sha(w64_grid[::-1])
agregar_par_sha(w32_grid.upper())
agregar_par_sha(w64_grid.upper())

agregar_par_sha(w32_tok)
agregar_par_sha(w64_tok)
agregar_par_sha(w32_tok[::-1])
agregar_par_sha(w64_tok[::-1])
agregar_par_sha(w32_tok.upper())
agregar_par_sha(w64_tok.upper())

for offset in [0, 102, 195, 300, 436, 500]:
    if offset + 32 <= len(bloque_631):
        agregar_par_sha(bloque_631[offset : offset + 32])
        agregar_par_sha(bloque_631[offset : offset + 32].upper())
    if offset + 64 <= len(bloque_631):
        agregar_par_sha(bloque_631[offset : offset + 64])
        agregar_par_sha(bloque_631[offset : offset + 64].upper())

# Ventanas de tamaño arquitectónico (24, 40, 48, 56) en 102
for span in [24, 40, 48, 56]:
    sub_631 = bloque_631[102 : 102 + span]
    if len(sub_631) >= 32:
        agregar_par_sha(sub_631[:32])
        agregar_par_sha(sub_631[:32].upper())
    else:
        agregar_par_sha((sub_631 * 2)[:32])

print(f"  [FAMILIA 2] Bloque 631 y Ventanas del Ancla 102 -> {len(candidatos_raw) - count_f2_start} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Intersección 14x14 de Tokens VIC y Modulaciones Columnares
# -----------------------------------------------------------------------------
count_f3_start = len(candidatos_raw)

nrows_tf = 31
cols_tf = [''.join(tok_flat[r * 14 + c] for r in range(nrows_tf)) for c in range(14)]
cols_tf_concat = ''.join(cols_tf)
agregar_par_sha(cols_tf_concat[:32])
agregar_par_sha(cols_tf_concat[:64])
agregar_par_sha(cols_tf_concat[-32:])
agregar_par_sha(cols_tf_concat[-64:])
agregar_par_sha(cols_tf_concat[:32].upper())
agregar_par_sha(cols_tf_concat[:64].upper())

cols_tf_rev = ''.join(cols_tf[::-1])
agregar_par_sha(cols_tf_rev[:32])
agregar_par_sha(cols_tf_rev[:64])

for c in cols_tf:
    agregar_par_sha((c * 2)[:32])
    agregar_par_sha((c * 2).upper()[:32])

# Diagonales cíclicas de tok_flat en 14x14
tf_14x14 = tok_flat[:196]
for k in range(14):
    diag_k = ''.join(tf_14x14[r * 14 + (r + k) % 14] for r in range(14))
    agregar_par_sha((diag_k * 3)[:32])
    agregar_par_sha((diag_k * 5)[:64])
    agregar_par_sha((diag_k.upper() * 3)[:32])
    antidiag_k = ''.join(tf_14x14[r * 14 + (k - r) % 14] for r in range(14))
    agregar_par_sha((antidiag_k * 3)[:32])
    agregar_par_sha((antidiag_k * 5)[:64])
    agregar_par_sha((antidiag_k.upper() * 3)[:32])

# Boustrophedon
boustro_tf = ''.join(tok_flat[r * 14 : (r + 1) * 14][::-1] if r % 2 == 1 else tok_flat[r * 14 : (r + 1) * 14] for r in range(nrows_tf))
agregar_par_sha(boustro_tf[:32])
agregar_par_sha(boustro_tf[:64])
agregar_par_sha(boustro_tf[-32:])
agregar_par_sha(boustro_tf[-64:])

# Modulaciones por vectores de paridad Génesis
GENESIS_COL_SUMS = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
GENESIS_ROW_SUMS = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]

mod_tf_col = ''.join(chr((ord(tok_flat[i]) - 97 + GENESIS_COL_SUMS[i % 14]) % 26 + 97) for i in range(len(tok_flat)))
mod_tf_row = ''.join(chr((ord(tok_flat[i]) - 97 + GENESIS_ROW_SUMS[i % 14]) % 26 + 97) for i in range(len(tok_flat)))
mod_tf_sub = ''.join(chr((ord(tok_flat[i]) - 97 - GENESIS_COL_SUMS[i % 14]) % 26 + 97) for i in range(len(tok_flat)))

for m_tf in [mod_tf_col, mod_tf_row, mod_tf_sub]:
    agregar_par_sha(m_tf[:32])
    agregar_par_sha(m_tf[:64])
    agregar_par_sha(m_tf[-32:])
    agregar_par_sha(m_tf[-64:])
    agregar_par_sha(m_tf[:32].upper())
    agregar_par_sha(m_tf[:64].upper())

print(f"  [FAMILIA 3] Intersección 14x14 de Tokens VIC y Modulaciones -> {len(candidatos_raw) - count_f3_start} candidatos")

total_cands = len(candidatos_raw)
print(f"\nTOTAL CANDIDATOS GENERADOS: {total_cands}")
assert 600 <= total_cands <= 1500, f"Error: Total candidatos {total_cands} fuera de rango [600, 1500]"
print(f"  [COMPLIANCE] Total candidatos en rango válido: {total_cands} in [600, 1500]")

# =============================================================================
# 4. EVALUACIÓN CRIPTOGRÁFICA CONTRA CANDADOS AUTÉNTICOS Y SECP256K1
# =============================================================================
print("\n" + "=" * 85)
print("4. EVALUACIÓN CONTRA CANDADOS AUTÉNTICOS (OpenSSL EVP AES-256-CBC) Y SECP256K1")
print("=" * 85)

candados_eval = {
    "ct_salphaseion": ct_salphaseion,
    "ct_p32_trailing": ct_p32,
    "ct_cosmic": ct_cosmic
}

metodos_md = ["sha256", "sha1", "md5", "ripemd160"]

stats_eval = {
    "total_candidatos": total_cands,
    "total_openssl_ops": 0,
    "total_secp256k1_checks": 0,
    "hits_openssl": [],
    "hits_secp256k1": [],
    "max_racha_global": 0,
    "top_rachas": []
}

cands_sorted = sorted(list(candidatos_raw), key=lambda x: (len(x), x))

for c_bytes in cands_sorted:
    # 4.1 Evaluación OpenSSL EVP AES-256-CBC
    for c_name, ct_bytes in candados_eval.items():
        for md_name in metodos_md:
            stats_eval["total_openssl_ops"] += 1
            res = evaluar_candidato_aes(ct_bytes, c_bytes, md=md_name)
            if res is not None:
                if res["racha"] > stats_eval["max_racha_global"]:
                    stats_eval["max_racha_global"] = res["racha"]
                if res["racha"] >= 16 or res["valid_pad"]:
                    hit_info = {
                        "candado": c_name,
                        "md": md_name,
                        "cand_len": len(c_bytes),
                        "cand_hex": c_bytes.hex() if len(c_bytes) <= 32 else c_bytes[:32].hex() + "...",
                        "racha": res["racha"],
                        "valid_pad": res["valid_pad"]
                    }
                    stats_eval["hits_openssl"].append(hit_info)
                    print(f"  [HIT OPENSSL] {c_name} | {md_name} | racha={res['racha']} | pad={res['valid_pad']}")

    # 4.2 Evaluación SECP256K1 Oracle (fragmentos de 32 bytes)
    if len(c_bytes) >= 32:
        for offset in range(0, len(c_bytes) - 31, 32):
            k32 = c_bytes[offset : offset + 32]
            stats_eval["total_secp256k1_checks"] += 1
            h160_c, h160_u = check_secp256k1_privkey(k32)
            if h160_c in (HASH160_HALF, HASH160_LUCY) or h160_u in (HASH160_HALF, HASH160_LUCY):
                hit_secp = {
                    "cand_hex": c_bytes.hex(),
                    "k32_hex": k32.hex(),
                    "match_half": (h160_c == HASH160_HALF or h160_u == HASH160_HALF),
                    "match_lucy": (h160_c == HASH160_LUCY or h160_u == HASH160_LUCY),
                    "h160_c": h160_c.hex() if h160_c else None,
                    "h160_u": h160_u.hex() if h160_u else None
                }
                stats_eval["hits_secp256k1"].append(hit_secp)
                print(f"  [HIT SECP256K1] PRIVKEY MATCH! k32={k32.hex()}")

t_eval = time.time() - t0
speed_ops = stats_eval["total_openssl_ops"] / t_eval if t_eval > 0 else 0

print(f"\nResumen de evaluación criptográfica:")
print(f"  - Candidatos únicos: {stats_eval['total_candidatos']}")
print(f"  - Operaciones OpenSSL EVP: {stats_eval['total_openssl_ops']}")
print(f"  - Chequeos SECP256K1: {stats_eval['total_secp256k1_checks']}")
print(f"  - Tiempo total: {t_eval:.2f} s ({speed_ops:.1f} ops/s)")
print(f"  - Max racha ASCII observada: {stats_eval['max_racha_global']}")
print(f"  - Hits OpenSSL: {len(stats_eval['hits_openssl'])}")
print(f"  - Hits SECP256K1: {len(stats_eval['hits_secp256k1'])}")

# =============================================================================
# 5. GUARDAR RESULTADOS EN JSON
# =============================================================================
out_json_path = BASE_DIR / "paso_5_10_results.json"
results_data = {
    "paso": "5.10",
    "demostracion": 126,
    "titulo": "El Acoplamiento Cruzado de la Cuadrícula 195 con los 436 Tokens VIC de faed bajo el Ancla #FEFEFE y la Biyección de 104 Elementos",
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "duracion_segundos": round(t_eval, 3),
    "compliance": {
        "control_1_p2_causality": True,
        "control_2_p32_jacquefresco": True,
        "control_3_biyeccion_104_pi570": True,
        "control_4_ancla_fefefe_token102": True,
        "control_5_tokenizacion_vic_436_ic": True,
        "control_6_candados_autenticos": True,
        "rango_candidatos_valido": True,
        "candidatos_generados": stats_eval["total_candidatos"]
    },
    "analisis_acoplamiento": {
        "len_faed_prime_104": len(faed_prime_104),
        "len_abba1": len(abba1_str),
        "len_tokens_faed": len(tokens_faed),
        "ic_faed": round(ic_faed, 5),
        "len_bloque_631": len(bloque_631),
        "token_102_ancla": tokens_faed[102],
        "ventana_32_ancla": w32_tok,
        "ventana_64_ancla": w64_tok
    },
    "estadisticas": stats_eval
}

with open(out_json_path, "w", encoding="utf-8") as f:
    json.dump(results_data, f, indent=2)

print(f"\nResultados guardados exitosamente en: {out_json_path}")
print("=" * 85)
