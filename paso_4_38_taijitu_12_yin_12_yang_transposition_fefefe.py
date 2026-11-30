#!/usr/bin/env python3
"""
Paso 4.38: Criptoanálisis del Taijitu de Génesis — Simetría Transpuesta de Celdas de Color (12 = 12),
Teorema Módulo 4 ((r - c) == 3 mod 4), Anomalías #FEFEFE e Índice 42, y Derivación de Claves Yin-Yang
Protocolo estricto: /strict-compliance (Modo Cognitivo de 3.er Orden).
"""

import sys
import os
import json
import base64
import hashlib
import time
from pathlib import Path
from PIL import Image
import numpy as np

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
    if 1 <= pad_len <= 16:
        if pt_padded[-pad_len:] == bytes([pad_len] * pad_len):
            pt_unpadded = pt_padded[:-pad_len]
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
        "racha": max_racha,
        "md": md
    }

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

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
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

# Control 2: Phase 3.2
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

# Control 3: Tablero Génesis 14x14 = 196 celdas
img = Image.open(BASE_DIR / "puzzle.png").convert("RGB")
arr = np.array(img)
cell_w = 1048.0 / 14.0
cell_h = 1047.0 / 14.0

lower_coords = [(r, c) for r in range(14) for c in range(14) if r > c]
upper_coords = [(r, c) for r in range(14) for c in range(14) if r < c]
diag_coords = [(r, c) for r in range(14) for c in range(14) if r == c]
assert len(lower_coords) == 91
assert len(upper_coords) == 91
assert len(diag_coords) == 14
assert len(lower_coords) + len(upper_coords) + len(diag_coords) == 196
print(f"  [CONTROL 3] Tablero Génesis verificado: 91 (Lower) + 14 (Diag) + 91 (Upper) = 196 celdas")

# Cargar bloques salphaseion
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup = json.load(f)
dbbi = soup["dbbi"]
assert len(dbbi) == 91
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
assert len(M91) == 91

dbbi_map = {coord: dbbi[i] for i, coord in enumerate(lower_coords)}
m91_map = {coord: M91[i] for i, coord in enumerate(upper_coords)}

# Clasificación de celdas por color
grid_color = {}
yin_colored = []
yang_colored = []
diag_colored = []
fefefe_cell = None

for r in range(14):
    for c in range(14):
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        pix = arr[cy, cx]
        R, G, B = int(pix[0]), int(pix[1]), int(pix[2])
        col = "."
        if R > 180 and G > 180 and B < 120:
            col = "Y"
        elif B > 150 and R < 120 and G < 120:
            col = "B"
        elif R == 254 and G == 254 and B == 254:
            col = "FEFEFE"
        grid_color[(r, c)] = col
        
        if col in ("Y", "B"):
            if r > c:
                yin_colored.append((r, c, col, dbbi_map[(r, c)]))
            elif r < c:
                yang_colored.append((r, c, col, m91_map[(r, c)]))
            else:
                diag_colored.append((r, c, col))
        elif col == "FEFEFE":
            fefefe_cell = (r, c, col, dbbi_map[(r, c)])

# Control 4: Equilibrio Absoluto Taijitu 12 = 12
assert len(yin_colored) == 12, f"Esperadas 12 celdas Yin, obtenidas {len(yin_colored)}"
assert len(yang_colored) == 12, f"Esperadas 12 celdas Yang, obtenidas {len(yang_colored)}"
assert len(diag_colored) == 0, f"Esperadas 0 celdas Diag, obtenidas {len(diag_colored)}"
assert len(yin_colored) + len(yang_colored) == 24
assert fefefe_cell == (7, 4, "FEFEFE", "g")
print(f"  [CONTROL 4] Equilibrio Taijitu demostrado: 12 Yin + 12 Yang = 24 celdas == pi(91)")
print(f"              Yin: 9 Azules + 3 Amarillas | Yang: 6 Azules + 6 Amarillas | Diag: 0")
print(f"              Anomalía FEFEFE en (7, 4): r-c = 3, ch = 'g'")

# Control 5: Teorema Universal Módulo 4 de Génesis
all_special_cells = yin_colored + [fefefe_cell] + yang_colored
assert len(all_special_cells) == 25
for r, c, col, ch in all_special_cells:
    diff_mod4 = (r - c) % 4
    assert diff_mod4 == 3, f"Fallo de congruencia en ({r}, {c}): (r - c) mod 4 = {diff_mod4} != 3"
print(f"  [CONTROL 5] Teorema Universal Módulo 4 verificado al 100% en las 25 celdas: (r - c) = 3 mod 4")

# Control 6: Integridad de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 6] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS: TAIJITU, TRANSPOSICIÓN Y MODULACIÓN
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS DEL TAIJITU Y ACOPLAMIENTO TRANSPUESTO")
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

# --- A. Cadenas Fundamentales Yin y Yang ---
yin_12_str = "".join(x[3] for x in yin_colored)       # "heibefffgifa"
yin_13_str = "".join(x[3] for x in sorted(yin_colored + [fefefe_cell], key=lambda x: (x[0], x[1]))) # "heigbefffgifa"
yang_12_str = "".join(x[3] for x in yang_colored)     # "sagkpklbedsf"

assert yin_12_str == "heibefffgifa"
assert yin_13_str == "heigbefffgifa"
assert yang_12_str == "sagkpklbedsf"

print(f"  Yin 12:  {yin_12_str}")
print(f"  Yin 13:  {yin_13_str} (con #FEFEFE 'g')")
print(f"  Yang 12: {yang_12_str}")

# --- B. Subgrupos de Color ---
yin_yellow = "".join(x[3] for x in yin_colored if x[2] == "Y")  # "ffi"
yin_blue = "".join(x[3] for x in yin_colored if x[2] == "B")    # "heibefgfa"

yang_yellow = "".join(x[3] for x in yang_colored if x[2] == "Y") # "albeds"
yang_blue = "".join(x[3] for x in yang_colored if x[2] == "B")   # "sgkpkf"

# --- C. Cadenas de Diferencias Transpuestas (r, c) <-> (c, r) ---
# Transpuestas para Yin: celda (r, c) con (c, r) en Yang
yin_trans_counterpart = "".join(m91_map[(x[1], x[0])] for x in yin_colored) # "tyytiaaehdel"
diff_yin_trans = "".join(chr(ord('a') + (ord(x[3]) - ord(m91_map[(x[1], x[0])])) % 26) for x in yin_colored) # "ogkiwffbzfbp"
diff_yin_trans_rev = "".join(chr(ord('a') + (ord(m91_map[(x[1], x[0])]) - ord(x[3])) % 26) for x in yin_colored) # "muqsevvzbvzl"
sum_yin_trans = "".join(chr(ord('a') + (ord(x[3]) - ord('a') + ord(m91_map[(x[1], x[0])]) - ord('a')) % 26) for x in yin_colored)

# Con FEFEFE (7, 4) <-> (4, 7): 'g' - 'h' = 'z'
yin_13_all = sorted(yin_colored + [fefefe_cell], key=lambda x: (x[0], x[1]))
diff_yin_13_trans = "".join(chr(ord('a') + (ord(x[3]) - ord(m91_map[(x[1], x[0])])) % 26) for x in yin_13_all)
diff_yin_13_trans_rev = "".join(chr(ord('a') + (ord(m91_map[(x[1], x[0])]) - ord(x[3])) % 26) for x in yin_13_all)

# Transpuestas para Yang: celda (r, c) con (c, r) en Yin
yang_trans_counterpart = "".join(dbbi_map[(x[1], x[0])] for x in yang_colored) # "bbbfbcheegde"
diff_yang_trans = "".join(chr(ord('a') + (ord(x[3]) - ord(dbbi_map[(x[1], x[0])])) % 26) for x in yang_colored) # "rzffoiexaxpb"
diff_yang_trans_rev = "".join(chr(ord('a') + (ord(dbbi_map[(x[1], x[0])]) - ord(x[3])) % 26) for x in yang_colored) # "jbvvmswdadlz"
sum_yang_trans = "".join(chr(ord('a') + (ord(x[3]) - ord('a') + ord(dbbi_map[(x[1], x[0])]) - ord('a')) % 26) for x in yang_colored)

# Diferencias directas posicionales i=0..11
diff_direct = "".join(chr(ord('a') + (ord(yin_12_str[i]) - ord(yang_12_str[i])) % 26) for i in range(12))
diff_direct_rev = "".join(chr(ord('a') + (ord(yang_12_str[i]) - ord(yin_12_str[i])) % 26) for i in range(12))
sum_direct = "".join(chr(ord('a') + (ord(yin_12_str[i]) - ord('a') + ord(yang_12_str[i]) - ord('a')) % 26) for i in range(12))

# --- D. Diagonales Modulares ---
# r - c = 3 en Yin (8 coloreadas + 1 FEFEFE)
diag_r_minus_c_3 = "".join(x[3] for x in sorted([c for c in yin_colored + [fefefe_cell] if c[0] - c[1] == 3], key=lambda x: (x[0], x[1])))
diag_r_minus_c_3_nofefe = "".join(x[3] for x in sorted([c for c in yin_colored if c[0] - c[1] == 3], key=lambda x: (x[0], x[1])))

# c - r = 5 en Yang (7 coloreadas)
diag_c_minus_r_5 = "".join(x[3] for x in sorted([c for c in yang_colored if c[1] - c[0] == 5], key=lambda x: (x[0], x[1])))

# c - r = 1 en Yang (3 coloreadas)
diag_c_minus_r_1 = "".join(x[3] for x in sorted([c for c in yang_colored if c[1] - c[0] == 1], key=lambda x: (x[0], x[1])))

# --- E. Intercalados Yin-Yang ---
interleave_yin_yang_12 = "".join(yin_12_str[i] + yang_12_str[i] for i in range(12))
interleave_yang_yin_12 = "".join(yang_12_str[i] + yin_12_str[i] for i in range(12))

# Lista de cadenas raíz
cadenas_raiz = [
    # Yin y Yang puros
    yin_12_str, yin_12_str[::-1],
    yin_13_str, yin_13_str[::-1],
    yang_12_str, yang_12_str[::-1],
    
    # Concatenaciones
    yin_12_str + yang_12_str,
    yang_12_str + yin_12_str,
    yin_13_str + yang_12_str,
    yang_12_str + yin_13_str,
    
    # Colores combinados
    yin_yellow + yang_yellow,
    yang_yellow + yin_yellow,
    yin_blue + yang_blue,
    yang_blue + yin_blue,
    yin_blue + yang_blue + yin_yellow + yang_yellow,
    yin_yellow + yang_yellow + yin_blue + yang_blue,
    
    # Intercalados
    interleave_yin_yang_12,
    interleave_yang_yin_12,
    
    # Cadenas de diferencias y sumas transpuestas
    diff_yin_trans, diff_yin_trans[::-1],
    diff_yin_trans_rev, diff_yin_trans_rev[::-1],
    sum_yin_trans, sum_yin_trans[::-1],
    diff_yin_13_trans, diff_yin_13_trans[::-1],
    diff_yin_13_trans_rev, diff_yin_13_trans_rev[::-1],
    
    diff_yang_trans, diff_yang_trans[::-1],
    diff_yang_trans_rev, diff_yang_trans_rev[::-1],
    sum_yang_trans, sum_yang_trans[::-1],
    
    # Concatenación de diferencias
    diff_yin_trans + diff_yang_trans,
    diff_yang_trans + diff_yin_trans,
    
    # Directas
    diff_direct, diff_direct_rev, sum_direct,
    
    # Diagonales
    diag_r_minus_c_3, diag_r_minus_c_3_nofefe,
    diag_c_minus_r_5, diag_c_minus_r_1,
    diag_r_minus_c_3 + diag_c_minus_r_5,
    diag_c_minus_r_5 + diag_r_minus_c_3,
]

for s in cadenas_raiz:
    add_cand(s)
    add_cand(s.upper())

print(f"  Cadenas raíz generadas: {len(cadenas_raiz)}")

# --- F. Modulación con Operadores Terminales y Claves de Resonancia ---
operadores = [
    "", "enter", "\n", "\r\n", " ",
    "yinyang", "salvation", "thispassword", "youwon", "desk",
    "ourfirsthintisyourlastcommand", "anstoo", "shabef", "causality",
    "fubcdoralethin", "fefefe", "matrixsumlist", "42"
]

delimitadores = ["", " ", "_", ":", "\n", "-"]

for s in list(candidatos_base):
    for op in operadores:
        if not op:
            continue
        for delim in delimitadores:
            # Prefijos y sufijos
            add_cand(f"{s}{delim}{op}")
            add_cand(f"{op}{delim}{s}")
            add_cand(f"{s.upper()}{delim}{op.upper()}")
            add_cand(f"{op.upper()}{delim}{s.upper()}")

print(f"  Candidatos tras modulación con operadores: {len(candidatos_base)}")

# --- G. Candidatos Multi-Línea Arquitectónicos (Part 1 + \n + Part 2) ---
for y in [yin_12_str, yin_13_str, diff_yin_trans, diag_r_minus_c_3]:
    for ya in [yang_12_str, diff_yang_trans, diag_c_minus_r_5]:
        add_cand(f"{y}\n{ya}")
        add_cand(f"{ya}\n{y}")
        add_cand(f"{y}\renter\r{ya}")
        add_cand(f"{y}\nenter\n{ya}")
        add_cand(f"shabef {y}\nshabef {ya}")
        add_cand(f"shabef {ya}\nshabef {y}")

# --- H. Conversión Polinómica a Enteros Base 26 y Curva Elíptica ---
for s in [yin_12_str, yin_13_str, yang_12_str, diff_yin_trans, diff_yang_trans,
          interleave_yin_yang_12, yin_12_str + yang_12_str, diff_yin_trans + diff_yang_trans]:
    # Base 26 a número grande
    val = 0
    for ch in s.lower():
        if 'a' <= ch <= 'z':
            val = val * 26 + (ord(ch) - ord('a'))
    
    # Probar como buffer de 32 bytes si cabe
    try:
        b_32 = val.to_bytes(32, "big")
        evaluar_secp(b_32, f"Base26_BE({s})")
        evaluar_secp(b_32[::-1], f"Base26_LE({s})")
    except OverflowError:
        # Si tiene más de 32 bytes, tomar los últimos 32 bytes y hash
        b_full = val.to_bytes((val.bit_length() + 7) // 8, "big")
        evaluar_secp(b_full[:32], f"Base26_top32({s})")
        evaluar_secp(b_full[-32:], f"Base26_bot32({s})")
    
    # Hash sha256 del valor y representación
    add_cand(str(val))
    add_cand(hex(val))
    add_cand(hex(val)[2:])

# Evaluar SECP en los hashes directos de las cadenas raíz
for s in cadenas_raiz:
    b_cand = s.encode("utf-8")
    h32 = hashlib.sha256(b_cand).digest()
    evaluar_secp(h32, f"SHA256_bytes({s[:16]})")
    evaluar_secp(h32[::-1], f"SHA256_bytes_LE({s[:16]})")
    h32_2 = hashlib.sha256(h32).digest()
    evaluar_secp(h32_2, f"DoubleSHA256_bytes({s[:16]})")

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
            
            # 1. Probar en ct_salphaseion
            res = evaluar_candidato_aes(ct_salph, p_bytes, md=md)
            if res and res["racha"] >= 20:
                hits_salph.append((cand, p_bytes, md, res["racha"], res["pt_padded"]))
                print(f"\n  [¡¡¡HIT SALPHASEION!!!] cand='{cand[:20]}' md={md} racha={res['racha']}")
                print(f"    Plaintext: {res['pt_padded'][:80]}")
            
            # 2. Probar en ct_p32_trailing
            res_trail = evaluar_candidato_aes(ct_p32_trail, p_bytes, md=md)
            if res_trail and res_trail["racha"] >= 20:
                hits_p32.append((cand, p_bytes, md, res_trail["racha"], res_trail["pt_padded"]))
                print(f"\n  [¡¡¡HIT P32_TRAILING!!!] cand='{cand[:20]}' md={md} racha={res_trail['racha']}")
                print(f"    Plaintext: {res_trail['pt_padded'][:80]}")
            
            # Si el plaintext descifrado tiene al menos 32 bytes, evaluar SECP
            if res_trail and res_trail["pt_padded"]:
                evaluar_secp(res_trail["pt_padded"][:32], f"pt_p32_off0:{cand[:12]}")
                if len(res_trail["pt_padded"]) >= 64:
                    evaluar_secp(res_trail["pt_padded"][32:64], f"pt_p32_off32:{cand[:12]}")
            
            # 3. Probar en ct_cosmic
            res_cosm = evaluar_candidato_aes(ct_cosmic, p_bytes, md=md)
            if res_cosm and res_cosm["racha"] >= 20:
                hits_cosmic.append((cand, p_bytes, md, res_cosm["racha"], res_cosm["pt_padded"]))
                print(f"\n  [¡¡¡HIT COSMIC VAULT!!!] cand='{cand[:20]}' md={md} racha={res_cosm['racha']}")
                print(f"    Plaintext: {res_cosm['pt_padded'][:80]}")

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
    "paso": "4.38",
    "descripcion": "Criptoanálisis del Taijitu de Génesis, Teorema Módulo 4 y Acoplamiento Transpuesto",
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

with open(BASE_DIR / "paso_4_38_results.json", "w", encoding="utf-8") as f:
    json.dump(resultado_final, f, indent=2)

print(f"\nResultados guardados exitosamente en: {BASE_DIR / 'paso_4_38_results.json'}")
