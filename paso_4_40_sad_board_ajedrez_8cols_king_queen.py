#!/usr/bin/env python3
"""
Paso 4.40: Criptoanálisis del Sad Board de Ajedrez (14x2):
Alineamiento de 8 Columnas (a..h), Separación del Punto en Columna 8,
Posiciones King/Queen (fubcd, oracle), y la Decodificación de SalPhaseIon y P32_Trailing.
Protocolo estricto: /strict-compliance (Modo Cognitivo de 3.er Orden).
"""

import sys
import os
import json
import base64
import hashlib
import time
from pathlib import Path

# Criptografía
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import ecdsa

# =============================================================================
# 0. CONFIGURACIÓN Y CONSTANTES
# =============================================================================
BASE_DIR = Path(__file__).resolve().parent

HALF_ADDR = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
HALF_HASH160 = "a9553269572a317e39f0f518cb87c1a0ee1dbae4"

LUCY_ADDR = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
LUCY_HASH160 = "4bc468447fe1b048ad030a2f9a125478eabc4ed6"

def hash160(data: bytes) -> bytes:
    h_sha = hashlib.sha256(data).digest()
    h_rip = hashlib.new("ripemd160", h_sha).digest()
    return h_rip

def check_secp256k1_privkey(k_bytes: bytes):
    if len(k_bytes) != 32:
        return False, None
    k_int = int.from_bytes(k_bytes, "big")
    if k_int <= 0 or k_int >= 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141:
        return False, None
    try:
        sk = ecdsa.SigningKey.from_secret_exponent(k_int, curve=ecdsa.SECP256k1)
        vk = sk.verifying_key
        # Compressed
        x = vk.pubkey.point.x()
        y = vk.pubkey.point.y()
        prefix = b"\x02" if (y % 2 == 0) else b"\x03"
        pub_c = prefix + x.to_bytes(32, "big")
        h160_c = hash160(pub_c).hex()
        if h160_c == HALF_HASH160:
            return True, "HALF"
        if h160_c == LUCY_HASH160:
            return True, "LUCY"
        # Uncompressed
        pub_u = b"\x04" + x.to_bytes(32, "big") + y.to_bytes(32, "big")
        h160_u = hash160(pub_u).hex()
        if h160_u == HALF_HASH160:
            return True, "HALF"
        if h160_u == LUCY_HASH160:
            return True, "LUCY"
    except Exception:
        pass
    return False, None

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

# =============================================================================
# 1. CARGA DE RECURSOS Y CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("=" * 80)
print("1. CARGA DE RECURSOS Y CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Cargar candados activos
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

# Control 3: Anatomía del Sad Board 14x2 = 28 caracteres
sad_board_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
assert len(sad_board_28) == 28
row1_14 = sad_board_28[:14] # "FUBCDORA.LETHI"
row2_14 = sad_board_28[14:] # "NGKYMVPS.JQZXW"
assert len(row1_14) == 14 and len(row2_14) == 14
assert row1_14[8] == "." and row2_14[8] == "."
print(f"  [CONTROL 3] Anatomía del Sad Board verificada: 14x2 = 28 caracteres")
print(f"              Fila 1 (14 cols): '{row1_14}' (punto en col 8)")
print(f"              Fila 2 (14 cols): '{row2_14}' (punto en col 8)")
print(f"              Bipartición: 8 cols ajedrez (a..h) + 1 separador (.) + 5 cols derecha")

# Control 4: Verificación analítica de vectores de ajedrez
sum_chess = "".join(chr(ord('a') + (ord(row1_14[i]) - ord('A') + ord(row2_14[i]) - ord('A')) % 26) for i in range(8))
diff_chess = "".join(chr(ord('a') + (ord(row1_14[i]) - ord(row2_14[i])) % 26) for i in range(8))
assert sum_chess == "salapjgs"
assert diff_chess == "sorertci"
assert sum_chess[:4] == "sala" # Testigo de SALVATION / SALPHASEION
print(f"  [CONTROL 4] Vectores canónicos de ajedrez demostrados:")
print(f"              - Suma modular 8 cols ajedrez: '{sum_chess}' (prefijo 'sala' verificado)")
print(f"              - Resta modular 8 cols ajedrez: '{diff_chess}'")

# Control 5: Reconstrucción de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS: SAD BOARD, COLUMNAS Y VECTORES DE AJEDREZ
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS DEL SAD BOARD Y AJEDREZ")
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

# --- A. Vectores de 8 Columnas de Ajedrez (a..h) ---
chess_r1 = row1_14[:8]  # "FUBCDORA"
chess_r2 = row2_14[:8]  # "NGKYMVPS"

# Concatenación columna por columna (FN, UG, BK, CY, DM, OV, RP, AS)
cols_chess_interleave = "".join(chess_r1[i] + chess_r2[i] for i in range(8)) # "FNUGBKCYDMOVRPAS"
cols_chess_interleave_rev = "".join(chess_r2[i] + chess_r1[i] for i in range(8)) # "NFGUKBYCMDVOpras"

# Inversas
diff_chess_rev = "".join(chr(ord('a') + (ord(chess_r2[i]) - ord(chess_r1[i])) % 26) for i in range(8))

# --- B. 5 Columnas de la Derecha (9..13) ---
right_r1 = row1_14[9:] # "LETHI"
right_r2 = row2_14[9:] # "JQZXW"

cols_right_interleave = "".join(right_r1[i] + right_r2[i] for i in range(5)) # "LJEQTZHXIW"
diff_right = "".join(chr(ord('a') + (ord(right_r1[i]) - ord(right_r2[i])) % 26) for i in range(5)) # "coukm"
sum_right = "".join(chr(ord('a') + (ord(right_r1[i]) - ord('A') + ord(right_r2[i]) - ord('A')) % 26) for i in range(5)) # "uusee"

# --- C. Cadenas Completas de 13 Letras (sin punto) y 14 Letras (con punto) ---
r1_clean = chess_r1 + right_r1 # "FUBCDORALETHI" (13 chars)
r2_clean = chess_r2 + right_r2 # "NGKYMVPSJQZXW" (13 chars)

sum_full_13 = sum_chess + sum_right # "salapjgsuusee"
diff_full_13 = diff_chess + diff_right # "sorertcicoukm"
diff_full_13_rev = diff_chess_rev + "".join(chr(ord('a') + (ord(right_r2[i]) - ord(right_r1[i])) % 26) for i in range(5))

# Con punto:
sum_full_14 = sum_chess + "." + sum_right # "salapjgs.uusee"
diff_full_14 = diff_chess + "." + diff_right # "sorertci.coukm"

cadenas_ajedrez = [
    # Sumas y diferencias modulares canónicas
    sum_chess, sum_chess.upper(),
    diff_chess, diff_chess.upper(),
    diff_chess_rev, diff_chess_rev.upper(),
    sum_full_13, sum_full_13.upper(),
    diff_full_13, diff_full_13.upper(),
    diff_full_13_rev, diff_full_13_rev.upper(),
    sum_full_14, sum_full_14.upper(),
    diff_full_14, diff_full_14.upper(),
    
    # Filas y columnas de ajedrez
    chess_r1, chess_r1.lower(),
    chess_r2, chess_r2.lower(),
    chess_r1 + chess_r2, (chess_r1 + chess_r2).lower(),
    chess_r2 + chess_r1, (chess_r2 + chess_r1).lower(),
    cols_chess_interleave, cols_chess_interleave.lower(),
    cols_chess_interleave_rev, cols_chess_interleave_rev.lower(),
    
    # Filas completas limpias
    r1_clean, r1_clean.lower(),
    r2_clean, r2_clean.lower(),
    r1_clean + r2_clean, (r1_clean + r2_clean).lower(),
    r2_clean + r1_clean, (r2_clean + r1_clean).lower(),
    
    # Piezas y casillas de ajedrez
    "fubcdking", "oraclequeen", "thingkymvps",
    "fubcdkingoraclequeen", "oraclequeenfubcdking",
    "FUBCDking", "ORACLEqueen", "THINGKYmvps",
    "fubcd-king", "oracle-queen", "thingky-mvps",
    
    # Movimientos notables de ajedrez
    "Rc6", "Rc6#", "Rg6c6", "Rg6-c6", "R6c6",
    "buddhist", "buddhistmove",
    "Ke1", "Kd1", "Qd1", "Qe1", "Kf1", "Kf2", "Qc6", "Qc6#"
]

for s in cadenas_ajedrez:
    add_cand(s)

print(f"  Cadenas raíz de ajedrez generadas: {len(cadenas_ajedrez)}")

# --- D. Modulación con Operadores y Directivas Terminales ---
operadores = [
    "", "enter", "\n", "\r\n", " ",
    "yinyang", "salvation", "thispassword", "ciaobellao", "bellaciao",
    "youwon", "desk", "ourfirsthintisyourlastcommand", "anstoo", "shabef", "causality"
]

delimitadores = ["", " ", "_", ":", "\n", "-"]

for s in list(candidatos_base):
    for op in operadores:
        if not op:
            continue
        for delim in delimitadores:
            add_cand(f"{s}{delim}{op}")
            add_cand(f"{op}{delim}{s}")
            add_cand(f"{s.upper()}{delim}{op.upper()}")
            add_cand(f"{op.upper()}{delim}{s.upper()}")

print(f"  Candidatos tras modulación con operadores: {len(candidatos_base)}")

# --- E. Candidatos Multi-Línea Arquitectónicos (Part 1 + \n + Part 2) ---
for y in [sum_chess, diff_chess, cols_chess_interleave, r1_clean]:
    for ya in [sum_full_13, diff_full_13, cols_right_interleave, r2_clean]:
        add_cand(f"{y}\n{ya}")
        add_cand(f"{ya}\n{y}")
        add_cand(f"{y}\r\n{ya}")
        add_cand(f"{ya}\r\n{y}")
        add_cand(f"{y}\nenter\n{ya}")
        add_cand(f"{ya}\nenter\n{y}")
        add_cand(f"shabef {y}\nshabef {ya}")
        add_cand(f"shabef {ya}\nshabef {y}")

# --- F. Conversión Polinómica a Enteros Base 26 y Curva Elíptica ---
for s in [sum_chess, diff_chess, sum_full_13, diff_full_13, cols_chess_interleave]:
    val = 0
    for ch in s.lower():
        if 'a' <= ch <= 'z':
            val = val * 26 + (ord(ch) - ord('a'))
    try:
        b_32 = val.to_bytes(32, "big")
        evaluar_secp(b_32, f"Base26_BE({s[:10]})")
        evaluar_secp(b_32[::-1], f"Base26_LE({s[:10]})")
    except OverflowError:
        b_full = val.to_bytes((val.bit_length() + 7) // 8, "big")
        evaluar_secp(b_full[:32], f"Base26_top32({s[:10]})")
        evaluar_secp(b_full[-32:], f"Base26_bot32({s[:10]})")
    add_cand(str(val))
    add_cand(hex(val))
    add_cand(hex(val)[2:])

# Evaluar SECP en los hashes de las cadenas raíz
for s in cadenas_ajedrez:
    b_cand = s.encode("utf-8")
    h32 = hashlib.sha256(b_cand).digest()
    evaluar_secp(h32, f"SHA256_bytes({s[:10]})")
    evaluar_secp(h32[::-1], f"SHA256_bytes_LE({s[:10]})")

print(f"Total candidatos base consolidados para evaluación: {len(candidatos_base)}")
print(f"Total evaluaciones directas SECP realizadas en preparación: {len(secp_vistos)}")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA BAJO LA LEY UNIVERSAL SHABEF
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP BAJO LA LEY UNIVERSAL SHABEF")
print("=" * 80)

t0 = time.time()
hits_salph = []
hits_p32 = []
hits_cosmic = []
total_evaluaciones_openssl = 0

cand_list = sorted(list(candidatos_base))
n_cands = len(cand_list)

for i, cand in enumerate(cand_list):
    b_cand = cand.encode("utf-8") if isinstance(cand, str) else cand
    h_sha = hashlib.sha256(b_cand).hexdigest()
    
    variantes_pass = [
        h_sha.lower().encode("ascii"),
        h_sha.upper().encode("ascii"),
        hashlib.sha256(b_cand).digest(),
        hashlib.sha256(hashlib.sha256(b_cand).digest()).hexdigest().lower().encode("ascii"),
        b_cand
    ]
    
    for p_bytes in variantes_pass:
        for md in ["sha256", "md5"]:
            total_evaluaciones_openssl += 1
            
            # 1. Probar en ct_salphaseion (96B)
            res = evaluar_candidato_aes(ct_salph, p_bytes, md=md)
            if res and res["valid_pad"] and res["racha"] >= 16:
                hits_salph.append((cand, p_bytes, md, res["racha"], res["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT SALPHASEION!!!] cand='{cand[:24]}' md={md} racha={res['racha']}")
                print(f"    Plaintext: {res['pt_unpadded']}")
            
            # 2. Probar en ct_p32_trailing (96B)
            res_trail = evaluar_candidato_aes(ct_p32_trail, p_bytes, md=md)
            if res_trail and res_trail["valid_pad"] and res_trail["racha"] >= 16:
                hits_p32.append((cand, p_bytes, md, res_trail["racha"], res_trail["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT P32_TRAILING!!!] cand='{cand[:24]}' md={md} racha={res_trail['racha']}")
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
                print(f"\n  [¡¡¡HIT COSMIC VAULT!!!] cand='{cand[:24]}' md={md} racha={res_cosm['racha']}")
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
print(f"  Candidatos base evaluados: {len(candidatos_base)}")
print(f"  Operaciones OpenSSL ejecutadas: {total_evaluaciones_openssl}")
print(f"  Evaluaciones elípticas SECP256K1: {len(secp_vistos)}")
print(f"  Hits SalPhaseIon: {len(hits_salph)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

resultado_final = {
    "paso": "4.40",
    "descripcion": "Criptoanálisis del Sad Board de Ajedrez (14x2), 8 Columnas y Posiciones King/Queen",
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

with open(BASE_DIR / "paso_4_40_results.json", "w", encoding="utf-8") as f:
    json.dump(resultado_final, f, indent=2)

print(f"\nResultados guardados exitosamente en: {BASE_DIR / 'paso_4_40_results.json'}")
