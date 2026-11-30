#!/usr/bin/env python3
"""
Paso 4.41: Criptoanálisis de la Rejilla 8x8 de tail_64:
Transposición Columnar y Cifrados Polialfabéticos con los Vectores de Ajedrez
salapjgs, sorertci, FUBCDORA y NGKYMVPS, y Derivación de Claves Elípticas para HALF y LUCY.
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

# Control 3: Anatomía de tail_64 (64 caracteres = 8x8 casillas de ajedrez)
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup = json.load(f)
dbbi = soup["dbbi"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
diff_full = "".join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi, M91))
tail_64 = diff_full[27:]
assert len(tail_64) == 64
t1_orig = tail_64[:32]
t2_orig = tail_64[32:]
assert len(t1_orig) == 32 and len(t2_orig) == 32
assert "desk" in t2_orig
print(f"  [CONTROL 3] tail_64 verificado: 64 caracteres = 8x8 casillas de ajedrez")
print(f"              T1 (32 chars): '{t1_orig}'")
print(f"              T2 (32 chars): '{t2_orig}' (contiene 'desk')")

# Control 4: Vectores canónicos de ajedrez
sad_board_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
row1_14 = sad_board_28[:14]
row2_14 = sad_board_28[14:]
sum_chess = "".join(chr(ord('a') + (ord(row1_14[i]) - ord('A') + ord(row2_14[i]) - ord('A')) % 26) for i in range(8))
diff_chess = "".join(chr(ord('a') + (ord(row1_14[i]) - ord(row2_14[i])) % 26) for i in range(8))
assert sum_chess == "salapjgs"
assert diff_chess == "sorertci"
print(f"  [CONTROL 4] Vectores canónicos de ajedrez verificados: sum='{sum_chess}', diff='{diff_chess}'")

# Control 5: Reconstrucción de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS: CRIPTOANÁLISIS 8x8 SOBRE TAIL_64
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: CRIPTOANÁLISIS 8x8 SOBRE TAIL_64")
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

# Matriz 8x8 de tail_64
grid_8x8 = [tail_64[i*8:(i+1)*8] for i in range(8)]

# Claves de 8 columnas de ajedrez
keys_ajedrez_8 = [
    ("FUBCDORA", "FUBCDORA"),
    ("NGKYMVPS", "NGKYMVPS"),
    ("salapjgs", "salapjgs"),
    ("sorertci", "sorertci"),
    ("imjwjhys", "imjwjhys"),
    ("salvation", "salvation"[:8]),
    ("yinyang", ("yinyang" * 2)[:8]),
    ("thispass", "thispassword"[:8]),
    ("fubcdking", "fubcdking"[:8]),
    ("oraclequ", "oraclequeen"[:8]),
    ("thingkym", "thingkymvps"[:8]),
]

cadenas_64_derivadas = []

# --- A. Transposiciones Columnares 8x8 ---
def transpose_8x8_cols(grid, perm):
    # Lectura columna por columna
    cols = []
    for c in perm:
        cols.append("".join(grid[r][c] for r in range(8)))
    return "".join(cols)

def transpose_8x8_rows(grid, perm):
    # Reordenamiento de columnas y luego lectura fila por fila
    rows = []
    for r in range(8):
        rows.append("".join(grid[r][c] for c in perm))
    return "".join(rows)

for label, k_str in keys_ajedrez_8:
    indexed = sorted(enumerate(k_str.lower()), key=lambda x: (x[1], x[0]))
    perm = [idx for idx, _ in indexed]
    perm_rev = perm[::-1]
    
    # 4 lecturas geométricas por permutación
    s_col = transpose_8x8_cols(grid_8x8, perm)
    s_col_rev = transpose_8x8_cols(grid_8x8, perm_rev)
    s_row = transpose_8x8_rows(grid_8x8, perm)
    s_row_rev = transpose_8x8_rows(grid_8x8, perm_rev)
    
    for s_name, s_val in [
        (f"TRANSP_COL_{label}", s_col),
        (f"TRANSP_COL_REV_{label}", s_col_rev),
        (f"TRANSP_ROW_{label}", s_row),
        (f"TRANSP_ROW_REV_{label}", s_row_rev),
    ]:
        cadenas_64_derivadas.append((s_name, s_val))

# --- B. Descifrados Polialfabéticos sobre tail_64 ---
for label, k_str in keys_ajedrez_8 + [
    ("salapjgsuusee", "salapjgsuusee"),
    ("sorertcicoukm", "sorertcicoukm"),
    ("FUBCDORALETHI", "FUBCDORALETHI"),
    ("NGKYMVPSJQZXW", "NGKYMVPSJQZXW"),
]:
    k_clean = k_str.lower().replace(".", "")
    L = len(k_clean)
    
    # Vigenère: P = (C - K) mod 26
    vig = "".join(chr(ord('a') + (ord(tail_64[i]) - ord(k_clean[i % L])) % 26) for i in range(64))
    # Beaufort: P = (K - C) mod 26
    beaf = "".join(chr(ord('a') + (ord(k_clean[i % L]) - ord(tail_64[i])) % 26) for i in range(64))
    # Variant Beaufort: P = (C + K) mod 26
    vbeaf = "".join(chr(ord('a') + (ord(tail_64[i]) - ord('a') + ord(k_clean[i % L]) - ord('a')) % 26) for i in range(64))
    
    cadenas_64_derivadas.append((f"VIG_{label}", vig))
    cadenas_64_derivadas.append((f"BEAF_{label}", beaf))
    cadenas_64_derivadas.append((f"VBEAF_{label}", vbeaf))

print(f"Cadenas de 64 caracteres derivadas del tablero 8x8: {len(cadenas_64_derivadas)}")

# --- C. Bipartición T1/T2, Evaluación Elíptica y Candidatos Base ---
for name, s64 in cadenas_64_derivadas:
    add_cand(s64)
    add_cand(s64.upper())
    
    # Bipartición en dos mitades de 32 bytes (Yin / Yang / HALF / LUCY)
    t1 = s64[:32]
    t2 = s64[32:]
    
    add_cand(t1)
    add_cand(t2)
    add_cand(t2 + t1)
    add_cand(t1.upper())
    add_cand(t2.upper())
    
    # Evaluar T1 y T2 directamente en SECP256K1
    b_t1 = t1.encode("ascii")
    b_t2 = t2.encode("ascii")
    evaluar_secp(b_t1, f"{name}:T1_ASCII")
    evaluar_secp(b_t1[::-1], f"{name}:T1_ASCII_LE")
    evaluar_secp(b_t2, f"{name}:T2_ASCII")
    evaluar_secp(b_t2[::-1], f"{name}:T2_ASCII_LE")
    
    # Evaluar conversión BigInt base 26 de T1 y T2
    for t_str, t_label in [(t1, "T1"), (t2, "T2")]:
        val = 0
        for ch in t_str.lower():
            if 'a' <= ch <= 'z':
                val = val * 26 + (ord(ch) - ord('a'))
        try:
            b_32 = val.to_bytes(32, "big")
            evaluar_secp(b_32, f"{name}:{t_label}_Base26_BE")
            evaluar_secp(b_32[::-1], f"{name}:{t_label}_Base26_LE")
        except OverflowError:
            b_full = val.to_bytes((val.bit_length() + 7) // 8, "big")
            evaluar_secp(b_full[:32], f"{name}:{t_label}_top32")
            evaluar_secp(b_full[-32:], f"{name}:{t_label}_bot32")
    
    # Evaluar SHA-256 de T1 y T2 en SECP256K1
    evaluar_secp(hashlib.sha256(b_t1).digest(), f"{name}:T1_SHA256")
    evaluar_secp(hashlib.sha256(b_t2).digest(), f"{name}:T2_SHA256")

# --- D. Modulación con Operadores y Directivas Terminales ---
operadores = [
    "", "enter", "\n", "\r\n", " ",
    "yinyang", "salvation", "thispassword", "ciaobellao",
    "youwon", "desk", "shabef", "causality", "fubcd", "oracle"
]

delimitadores = ["", " ", "_", ":", "\n"]

for s in list(candidatos_base):
    for op in operadores:
        if not op:
            continue
        for delim in delimitadores:
            add_cand(f"{s}{delim}{op}")
            add_cand(f"{op}{delim}{s}")
            add_cand(f"{s.upper()}{delim}{op.upper()}")
            add_cand(f"{op.upper()}{delim}{s.upper()}")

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
    "paso": "4.41",
    "descripcion": "Criptoanálisis de la Rejilla 8x8 de tail_64, Vectores de Ajedrez y Derivación Elíptica",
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

with open(BASE_DIR / "paso_4_41_results.json", "w", encoding="utf-8") as f:
    json.dump(resultado_final, f, indent=2)

print(f"\nResultados guardados exitosamente en: {BASE_DIR / 'paso_4_41_results.json'}")
