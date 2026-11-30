"""
EXPERIMENTO 129: Ensamblaje Directo de la Fórmula Cósmica sobre ct_cosmic.txt
Prueba Exhaustiva de Combinaciones de los 4 Ingredientes:
yellowblueprimes * matrixsumlist * lastwordsbeforearchichoice * yinyang
Protocolo de Calidad Rigurosa / Strict Compliance / GSMG.IO 5 BTC Puzzle
"""

import json
import base64
import hashlib
from itertools import permutations
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Cargar ct_cosmic
with open('puzzles/gsmg_5btc/ct_cosmic.txt', 'rb') as f:
    raw_data = f.read().strip()
COSMIC_BYTES = base64.b64decode(raw_data) if not raw_data.startswith(b'Salted__') else raw_data
SALT = COSMIC_BYTES[8:16]
CT = COSMIC_BYTES[16:]

print(f"Cosmic CT cargado: {len(CT)} bytes (Salt: {SALT.hex()})")

# 2. Cargar Candidatos de Ingredientes
# Ingrediente 1: yellowblueprimes
with open('puzzles/gsmg_5btc/candidatos_yellowblueprimes.json', 'r', encoding='utf-8') as f:
    ybp_json = json.load(f)
CAND_YBP = [item['valor'] for item in ybp_json]

# Ingrediente 2: matrixsumlist
CAND_MSL = [
    "6108766549978798108108736759668",
    "matrixsumlist",
    "101",
    "104"
]

# Ingrediente 3: lastwordsbeforearchichoice
CAND_LWBAC = [
    "ciaobellao",
    "lastwordsbeforearchichoice",
    "theone",
    "yourselfselfgoodlucknever",
    "never",
    "goodlucknever"
]

# Ingrediente 4: yinyang
CAND_YY = [
    "point to yin",
    "POINT TO YIN",
    "pointtoyin",
    "POINTTOYIN",
    "bbaebhhffcci",
    "69",
    "555",
    "82",
    "163",
    "fefefe",
    "FEFEFE",
    "salvation",
    "SalPhaseIon",
    "yinyang",
    "YINYANG",
    "yin yang",
    "YIN YANG",
    "yin",
    "yang"
]

def evp_bytes_to_key(password: bytes, salt: bytes, hash_func=hashlib.sha256, key_len=32, iv_len=16):
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = hash_func(d_i + password + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Involución H8
def h8_byte_transform(b: bytes) -> bytes:
    rev_bits = [int(f'{byte:08b}'[::-1], 2) for byte in b]
    return bytes(rev_bits[::-1])

# Generar combinaciones de los 4 ingredientes
separators = ["", " ", ".", ":", "-"]

total_tested = 0
hits = []

print("==================================================================")
print("EXPERIMENTO 129: ENSAMBLAJE DE 4 INGREDIENTES SOBRE COSMIC")
print("==================================================================")

# Probar orden canónico: YBP + MSL + LWBAC + YY y variantes
for ybp in CAND_YBP:
    for msl in CAND_MSL:
        for lw in CAND_LWBAC:
            for yy in CAND_YY:
                # Probar los 2 órdenes principales:
                # 1. Canónico H8: YBP, MSL, LWBAC, YY
                # 2. Sopa: MSL, LWBAC, YBP, YY
                ordenes = [
                    (ybp, msl, lw, yy),
                    (msl, lw, ybp, yy),
                    (yy, ybp, msl, lw)
                ]
                
                for p1, p2, p3, p4 in ordenes:
                    for sep in ["", " "]:
                        cand_str = f"{p1}{sep}{p2}{sep}{p3}{sep}{p4}"
                        b_raw = cand_str.encode('utf-8')
                        
                        # Formas a probar:
                        # - Texto plano
                        # - sha256(texto) hex
                        # - sha256(texto) raw
                        # - H8(texto)
                        pwd_forms = [
                            b_raw,
                            hashlib.sha256(b_raw).hexdigest().encode('utf-8'),
                            hashlib.sha256(b_raw).digest(),
                            h8_byte_transform(b_raw)
                        ]
                        
                        for pwd_bytes in pwd_forms:
                            for hfunc in [hashlib.sha256, hashlib.md5]:
                                total_tested += 1
                                key, iv = evp_bytes_to_key(pwd_bytes, SALT, hfunc)
                                cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
                                dec = cipher.decryptor()
                                try:
                                    pt = dec.update(CT) + dec.finalize()
                                    pad = pt[-1]
                                    if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                                        clean = pt[:-pad]
                                        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                                        ratio = printable / len(clean) if clean else 0
                                        if ratio >= 0.60:
                                            hits.append((cand_str, hfunc.__name__, clean[:60], ratio))
                                            print(f"🎯 [HIT EN COSMIC!] PWD: {cand_str[:40]} | KDF: {hfunc.__name__} | Ratio: {ratio:.2f}")
                                            print(f"   PT sample: {clean[:80]}")
                                except Exception:
                                    pass

print(f"Total combinaciones probadas: {total_tested:,}")
print(f"Hits legítimos encontrados: {len(hits)}")
print("==================================================================")

