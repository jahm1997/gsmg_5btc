"""
EXPERIMENTO 133: Operación Quirúrgica Puente Génesis 163 ('#FEFEFE' / 'POINT TO YIN')
Inversión de Bit 163 en la Semilla Génesis, Operador 'shabef' y Cruce con 'thispassword' y 'enter'
Protocolo de Rigor Estricto / Strict Compliance / GSMG.IO 5 BTC Puzzle
"""

import os
import sys
import base64
import hashlib
from typing import Dict, List, Tuple, Set
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

def cargar_oraculo(path: str) -> bytes:
    with open(path, 'rb') as f:
        data = f.read().strip()
    return base64.b64decode(data) if not data.startswith(b'Salted__') else data

SALPH_RAW = cargar_oraculo('puzzles/gsmg_5btc/ct_salphaseion.txt')
P32_RAW = cargar_oraculo('puzzles/gsmg_5btc/ct_p32_trailing.txt')
COSMIC_RAW = cargar_oraculo('puzzles/gsmg_5btc/ct_cosmic.txt')

ORACULOS = {
    'salph_inner (80B)': SALPH_RAW,
    'p32_trailing (80B)': P32_RAW
}

def evp_bytes_to_key(password: bytes, salt: bytes, hash_func=hashlib.sha256, key_len=32, iv_len=16) -> Tuple[bytes, bytes]:
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = hash_func(d_i + password + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def intentar_descifrado(ct_raw: bytes, pwd_bytes: bytes, hash_func) -> Tuple[bytes, float]:
    salt = ct_raw[8:16]
    ct = ct_raw[16:]
    key, iv = evp_bytes_to_key(pwd_bytes, salt, hash_func)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    dec = cipher.decryptor()
    try:
        pt = dec.update(ct) + dec.finalize()
        pad = pt[-1]
        if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
            clean = pt[:-pad]
            if len(clean) > 0:
                printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                ratio = printable / len(clean)
                if ratio >= 0.60:
                    return clean, ratio
    except Exception:
        pass
    return b'', 0.0

# 1. Definir variantes de la semilla con el bit 163 (#FEFEFE)
SEEDS_GENESIS = [
    # Semilla pura normal
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "http://gsmg.io/theseedisplanted",
    "https://gsmg.io/theseedisplanted",
    
    # Inversión bit 3 MSB ('~' - ASCII 126)
    "theseedispla~ted",
    "gsmg.io/theseedispla~ted",
    
    # Inversión bit 3 LSB ('f' - ASCII 102)
    "theseedisplafted",
    "gsmg.io/theseedisplafted",
    
    # Inversión a DEL (ASCII 127)
    "theseedispla\x7fted",
    "gsmg.io/theseedispla\x7fted",
    
    # Reemplazo por valor de la celda #FEFEFE
    "theseedisplaFEFEFEted",
    "theseedispla254ted",
    "theseedispla82ted",
    "theseedispla163ted",
    
    # Formas con mayúsculas
    "THESEEDISPLANTED",
    "GSMG.IO/THESEEDISPLANTED"
]

# 2. Operador shabef: Pre-computar hashes SHA-256 (hex y raw)
HASHES_SEEDS = []
for s in SEEDS_GENESIS:
    b_s = s.encode('utf-8')
    HASHES_SEEDS.append((s, hashlib.sha256(b_s).hexdigest()))
    HASHES_SEEDS.append((s + "\n", hashlib.sha256(b_s + b'\n').hexdigest()))

# 3. Ensamblajes quirúrgicos con thispassword y enter
candidatos_passwords: Set[bytes] = set()

# A. Hashes directos y cadenas directas
for s, h in HASHES_SEEDS:
    candidatos_passwords.add(h.encode('utf-8'))
    candidatos_passwords.add(bytes.fromhex(h))
    candidatos_passwords.add(s.encode('utf-8'))

# B. Cruces con thispassword y enter
for s, h in HASHES_SEEDS:
    for tp in ["thispassword", "this password"]:
        # Concatenaciones hex
        candidatos_passwords.add(f"{tp}{h}".encode('utf-8'))
        candidatos_passwords.add(f"{tp} {h}".encode('utf-8'))
        candidatos_passwords.add(f"{tp}\n{h}".encode('utf-8'))
        candidatos_passwords.add(f"{tp}:{h}".encode('utf-8'))
        candidatos_passwords.add(f"{h}{tp}".encode('utf-8'))
        
        # Con enter
        candidatos_passwords.add(f"{tp}\nenter\n{h}".encode('utf-8'))
        candidatos_passwords.add(f"{h}\nenter".encode('utf-8'))
        
        # Hash de la unión: sha256(thispassword + seed)
        union1 = hashlib.sha256(f"{tp}{s}".encode('utf-8')).hexdigest().encode('utf-8')
        union2 = hashlib.sha256(f"{tp} {s}".encode('utf-8')).hexdigest().encode('utf-8')
        union3 = hashlib.sha256(f"{tp}\n{s}".encode('utf-8')).hexdigest().encode('utf-8')
        candidatos_passwords.add(union1)
        candidatos_passwords.add(union2)
        candidatos_passwords.add(union3)
        candidatos_passwords.add(bytes.fromhex(union1.decode('utf-8')))

# C. Cruce con 'our first hint is your last command'
hint_last = "our first hint is your last command"
for s, h in HASHES_SEEDS[:8]:
    candidatos_passwords.add(hashlib.sha256(f"{hint_last}{h}".encode('utf-8')).hexdigest().encode('utf-8'))
    candidatos_passwords.add(hashlib.sha256(f"{hint_last} {s}".encode('utf-8')).hexdigest().encode('utf-8'))
    candidatos_passwords.add(hashlib.sha256(f"{hint_last}\n{s}".encode('utf-8')).hexdigest().encode('utf-8'))
    candidatos_passwords.add(hashlib.sha256(f"{hint_last}\nenter\n{s}".encode('utf-8')).hexdigest().encode('utf-8'))

print("==================================================================")
print("EXPERIMENTO 133: OPERACIÓN QUIRÚRGICA PUENTE GÉNESIS 163")
print("==================================================================")
print(f"Total de candidatos únicos de contraseña: {len(candidatos_passwords)}")

kdfs = [
    ('sha256', hashlib.sha256),
    ('md5', hashlib.md5)
]

total_ops = len(candidatos_passwords) * len(kdfs) * len(ORACULOS)
print(f"Total de operaciones AES programadas: {total_ops:,}")
print("------------------------------------------------------------------")

hits: List[Dict] = []
ops = 0

for oname, ct_data in ORACULOS.items():
    for pwd in candidatos_passwords:
        for kdf_name, kdf_func in kdfs:
            ops += 1
            pt, ratio = intentar_descifrado(ct_data, pwd, kdf_func)
            if pt:
                hits.append({
                    'oraculo': oname,
                    'pwd': repr(pwd[:40]),
                    'kdf': kdf_name,
                    'ratio': ratio,
                    'plaintext': pt
                })
                print(f"🎯 [HIT EN {oname}] KDF: {kdf_name} | Ratio: {ratio:.2f}")
                print(f"   Clave: {repr(pwd[:40])}")
                print(f"   Texto: {pt}")

print("------------------------------------------------------------------")
print(f"Operaciones AES ejecutadas: {ops:,}")
print(f"Hits legítimos encontrados: {len(hits)}")
print("==================================================================")

