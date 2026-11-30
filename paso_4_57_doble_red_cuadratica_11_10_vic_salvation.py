# -*- coding: utf-8 -*-
"""
Paso 4.57: Criptoanálisis de la Doble Red Cuadrática 11^2 = 121 -> 10^2 = 100:
La Condensación de 24 Celdas en 21 Tokens, la Matriz VIC de 10x10 sobre dbbi + faed,
el Núcleo 8x8 de 64 Tokens, y la Extracción de la Clave de Salvación (Gate 1 y Gate 2)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Demostración matemática analítica de la Doble Red Cuadrática:
      len(dbbi + faed) = 91 + 570 = 661
      pi(661) = 121 = 11^2 (Red 11x11 de caracteres primos)
      chars_121 tokenizados con escapes ('g', 'i') -> exactamente 100 tokens (10^2 = 100)
      chars_24 (Génesis) tokenizados con escapes ('g', 'i') -> exactamente 21 tokens (prefijo canónico de 21)
  - Control 4: Verificación de payload_91 con YOUWON en [21:27] y DESK en [71:75], y tail_64[44:48] == "DESK"
  - Control 5: Sad Board 7-9-9-1 y 25 tokens de checkerboard verificados al 100%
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

# Control 3: Demostración matemática analítica de la Doble Red Cuadrática
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0: return False
    return True

with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
faed = soup_data["faed"]
soup_661 = dbbi + faed

assert len(dbbi) == 91
assert len(faed) == 570
assert len(soup_661) == 661

primes_661 = [p for p in range(1, 662) if is_prime(p)]
assert len(primes_661) == 121 # pi(661) = 121 = 11^2

chars_121 = "".join(soup_661[p-1] for p in primes_661)
assert len(chars_121) == 121

# Tokenización con escapes 'g' (fila 1) e 'i' (fila 2)
def tokenize_checkerboard(s):
    toks = []
    idx = 0
    while idx < len(s):
        c = s[idx]
        if c in ('g', 'i') and idx + 1 < len(s):
            toks.append(c + s[idx+1])
            idx += 2
        else:
            toks.append(c)
            idx += 1
    return toks

toks_100 = tokenize_checkerboard(chars_121)
assert len(toks_100) == 100 # 10^2 = 100 exactos!

# Condensación de las 24 celdas primas de dbbi en 21 tokens
chars_24 = "".join(dbbi[p-1] for p in primes_661 if p <= 91)
assert len(chars_24) == 24
toks_21 = tokenize_checkerboard(chars_24)
assert len(toks_21) == 21 # Origen del número 21!
assert toks_100[:21] == toks_21

print(f"  [CONTROL 3] Ley de Doble Red Cuadrática 11^2 = 121 -> 10^2 = 100 demostrada:")
print(f"              len(dbbi + faed) = 661 caracteres base 9")
print(f"              pi(661) = 121 = 11^2 (Red 11x11 de caracteres primos)")
print(f"              chars_121 tokenizados -> exactamente 100 tokens (10^2 = 100, Matriz VIC)")
print(f"              chars_24 (Génesis) tokenizados -> exactamente 21 tokens (Prefijo YOUWON)")

# Control 4: Verificación de payload_91 y tail_64 con DESK
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
assert len(M91) == 91
diff_vec = [((ord(d) - ord('a')) - (ord(m) - ord('A'))) % 26 for d, m in zip(dbbi, M91)]
payload_91 = "".join(chr(ord('A') + v) for v in diff_vec)
assert payload_91[21:27] == "YOUWON"
tail_64 = payload_91[-64:]
assert len(tail_64) == 64
assert tail_64[44:48] == "DESK"
print(f"  [CONTROL 4] Testigos YOUWON y DESK en payload_91 verificados al 100%")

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
# 2. OPERADORES SOBRE LA MATRIZ VIC 10x10 Y EXTRACCIÓN DEL NÚCLEO 8x8 (64)
# =============================================================================
print("\n" + "=" * 80)
print("2. OPERADORES SOBRE LA MATRIZ VIC 10x10 Y EXTRACCIÓN DEL NÚCLEO 8x8 (64)")
print("=" * 80)

def aplicar_transposiciones_10x10(seq_100):
    """Aplica operadores geométricos sobre la matriz 10x10 de 100 elementos."""
    assert len(seq_100) == 100
    out = {}
    M = [seq_100[r*10:(r+1)*10] for r in range(10)]
    
    # 1. Transpuesta canónica M^T (lectura por columnas descendente)
    col_down = []
    for c in range(10):
        for r in range(10):
            col_down.append(M[r][c])
    out["col_down"] = col_down
    
    # 2. Columnas ascendente
    col_up = []
    for c in range(10):
        for r in range(9, -1, -1):
            col_up.append(M[r][c])
    out["col_up"] = col_up

    # 3. Serpiente horizontal (boustrophedon)
    snake_h = []
    for r in range(10):
        if r % 2 == 0: snake_h.extend(M[r])
        else: snake_h.extend(reversed(M[r]))
    out["snake_h"] = snake_h

    # 4. Serpiente vertical
    snake_v = []
    for c in range(10):
        if c % 2 == 0:
            for r in range(10): snake_v.append(M[r][c])
        else:
            for r in range(9, -1, -1): snake_v.append(M[r][c])
    out["snake_v"] = snake_v

    # 5. Permutaciones de 10 columnas gobernadas por claves canónicas de 10 caracteres
    key_words_10 = [
        ("YELLOWBLUE", "YELLOWBLUE"),
        ("CIAOBELLAO", "CIAOBELLAO"),
        ("SALPHASEIO", "SALPHASEIO"),
        ("SALVATION1", "SALVATION1"),
        ("THISPASSWO", "THISPASSWO"),
        ("MATRIXSUML", "MATRIXSUML"),
        ("ESTONIAN10", "ESTONIAN10"),
        ("ATONESIRBC", "ATONESIRBC"),
        ("GENESIS_BL", "2222275723"),
        ("GENESIS_YE", "1888666912"),
        ("YINYANGYIN", "YINYANGYIN")
    ]
    
    for kw_name, kw in key_words_10:
        perm = sorted(range(10), key=lambda i: kw[i])
        res_r = []
        for r in range(10):
            for c_idx in perm: res_r.append(M[r][c_idx])
        out[f"kw_{kw_name}"] = res_r
        
        res_c = []
        for c_idx in perm:
            for r in range(10): res_c.append(M[r][c_idx])
        out[f"kw_{kw_name}_tr"] = res_c

    # 6. Extracción del Núcleo Central 8x8 (filas 1..8, columnas 1..8) -> exactamente 64 elementos
    core_64 = []
    for r in range(1, 9):
        for c in range(1, 9):
            core_64.append(M[r][c])
    out["core_8x8_row"] = core_64
    
    core_64_tr = []
    for c in range(1, 9):
        for r in range(1, 9):
            core_64_tr.append(M[r][c])
    out["core_8x8_col"] = core_64_tr

    return out

# =============================================================================
# 3. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS
# =============================================================================
print("\n" + "=" * 80)
print("3. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS")
print("=" * 80)

candidatos_base = set()

def add_cand(c):
    if c is None: return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

alphabets = {
    "sad_noW": sad_board[:25],
    "sad_noJ": sad_board.replace("J", ""),
    "sad_noQ": sad_board.replace("Q", ""),
    "sad_noX": sad_board.replace("X", ""),
    "sad_noZ": sad_board.replace("Z", ""),
    "sad_rev": sad_board[:25][::-1]
}

# 1. Transposición a nivel de Tokens sobre la Matriz VIC 10x10 (toks_100)
print("  Aplicando transposiciones 10x10 sobre los 100 tokens de dbbi + faed...")
trans_toks_100 = aplicar_transposiciones_10x10(toks_100)

for a_name, alpha_25 in alphabets.items():
    tbl = {t: ch for t, ch in zip(board_order_toks, alpha_25)}
    
    for op_name, seq in trans_toks_100.items():
        dec_seq = "".join(tbl.get(t, "?") for t in seq)
        
        # Si la secuencia resultante es de 64 (ej. core_8x8)
        if len(dec_seq) == 64:
            add_cand(dec_seq)
            add_cand(dec_seq.lower())
            add_cand(dec_seq[:32])
            add_cand(dec_seq[32:])
            add_cand(f"{dec_seq[:32]}{dec_seq[32:]}")
            add_cand(f"{dec_seq[:32]}enter{dec_seq[32:]}")
            add_cand(f"{dec_seq[:32]}\n{dec_seq[32:]}")
            add_cand(f"{dec_seq[:32]}\r\n{dec_seq[32:]}")
        elif len(dec_seq) == 100:
            # Ventanas deslizantes de 64 caracteres (100 - 64 + 1 = 37 ventanas)
            for off in range(0, 37):
                w64 = dec_seq[off:off+64]
                add_cand(w64)
                add_cand(w64.lower())
                add_cand(w64[:32])
                add_cand(w64[32:])
                add_cand(f"{w64[:32]}{w64[32:]}")
                add_cand(f"{w64[:32]}enter{w64[32:]}")

# 2. Decodificación directa de toks_100 seguida de Transposición a nivel de Caracteres
print("  Decodificando toks_100 con alfabetos de checkerboard y transponiendo caracteres...")
for a_name, alpha_25 in alphabets.items():
    tbl = {t: ch for t, ch in zip(board_order_toks, alpha_25)}
    raw_dec_100 = "".join(tbl.get(t, "?") for t in toks_100)
    
    trans_chars_100 = aplicar_transposiciones_10x10(raw_dec_100)
    for op_name, chars in trans_chars_100.items():
        s = "".join(chars)
        if len(s) == 64:
            add_cand(s)
            add_cand(s.lower())
            add_cand(s[:32])
            add_cand(s[32:])
        elif len(s) == 100:
            add_cand(s[:64])
            add_cand(s[-64:])
            add_cand(s[:64].lower())
            add_cand(s[-64:].lower())
            add_cand(s[:32])
            add_cand(s[32:64])

# 3. Mapeo del prefijo de 21 tokens (Génesis) y modulación con el testigo DESK
print("  Integrando el prefijo de 21 tokens de Génesis con el testigo DESK...")
for a_name, alpha_25 in alphabets.items():
    tbl = {t: ch for t, ch in zip(board_order_toks, alpha_25)}
    dec_21 = "".join(tbl.get(t, "?") for t in toks_21) # 21 chars
    add_cand(dec_21)
    add_cand(dec_21.lower())
    
    # Combinación canónica con DESK y directivas
    for d in ["DESK", "yinyang", "salvation", "42", "#FEFEFE", "104"]:
        add_cand(f"{dec_21}{d}")
        add_cand(f"{d}{dec_21}")
        add_cand(f"{dec_21}_{d}")
        add_cand(f"{dec_21}enter{d}")

# 4. Modulaciones con Directivas de Terminal y Salvación sobre los mejores bloques de 64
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

core_samples = [
    "".join(tbl.get(t, "?") for t in trans_toks_100["core_8x8_row"]),
    "".join(tbl.get(t, "?") for t in trans_toks_100["core_8x8_col"])
]

for s in core_samples:
    for d in directivas:
        add_cand(f"{s[:32]}{d}")
        add_cand(f"{d}{s[:32]}")
        add_cand(f"{s[:32]}_{d}")
        add_cand(f"{s[:32]} {d}")
        add_cand(f"{s[:32]}{d}{s[32:64]}")
        add_cand(f"{s[:32]}enter{s[32:64]}")

print(f"  Total de candidatos base consolidados para evaluación: {len(candidatos_base)}")

# =============================================================================
# 4. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("4. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1")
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
# 5. REPORTE Y PERSISTENCIA DE RESULTADOS
# =============================================================================
print("\n" + "=" * 80)
print("5. REPORTE Y PERSISTENCIA DE RESULTADOS")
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
    "paso": "4.57",
    "descripcion": "Criptoanálisis de la Doble Red Cuadrática 11^2=121 -> 10^2=100, Matriz VIC 10x10 y Núcleo 8x8 de 64 Tokens",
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

output_path = BASE_DIR / "paso_4_57_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"\nResultados guardados exitosamente en: {output_path}")
