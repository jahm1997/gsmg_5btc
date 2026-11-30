"""
EXPERIMENTO 130: Análisis Criptográfico de Entidades Públicas
Lucy / Better Half, Ecosistema Narrativo ('Hello Friend', Pop Culture) y Cruce Estructural Note B / Invariante 104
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

def pbkdf2_kdf(password: bytes, salt: bytes, iters=1000, key_len=32, iv_len=16) -> Tuple[bytes, bytes]:
    dk = hashlib.pbkdf2_hmac('sha256', password, salt, iters, dklen=key_len + iv_len)
    return dk[:key_len], dk[key_len:key_len + iv_len]

def intentar_descifrado(ct_raw: bytes, key: bytes, iv: bytes) -> Tuple[bytes, float]:
    salt = ct_raw[8:16]
    ct = ct_raw[16:]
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
                if ratio >= 0.65:
                    return clean, ratio
    except Exception:
        pass
    return b'', 0.0

def generar_candidatos() -> Set[bytes]:
    cands: Set[bytes] = set()
    
    # 1. Entidades de Lucy / Better Half (Públicas en Blockchain y Mensaje M91)
    lucy_tokens = [
        "lucy",
        "Lucy",
        "LUCY",
        "better half",
        "betterhalf",
        "Better Half",
        "BETTER HALF",
        "half and better half",
        "halfandbetterhalf",
        "HALF AND BETTER HALF",
        "17ucy1",
        "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
        "lucy in the sky with diamonds",
        "Lucy in the Sky with Diamonds",
        "LUCY IN THE SKY WITH DIAMONDS",
        "lucy in the sky",
        "lucyintheskywithdiamonds",
        "lucyinthesky"
    ]
    
    # 2. Entidades Narrativas Públicas ("Friends" / Pop Culture)
    friend_tokens = [
        # Mr. Robot (Fase 2)
        "hello friend",
        "hello, friend",
        "hellofriend",
        "Hello Friend",
        "Hello, friend",
        "HELLO FRIEND",
        "fsociety",
        "f society",
        "FSOCIETY",
        "elliot alderson",
        "elliot",
        
        # The Beatles / Música
        "with a little help from my friends",
        "withalittlehelpfrommyfriends",
        "With a Little Help from My Friends",
        "friends and family",
        "friendsandfamily",
        "close friends",
        "closefriends",
        
        # The Matrix (Fase 3.2)
        "neomorphmorpheustrinity",
        "trinity",
        "morpheus",
        "neo",
        "nabucodonosor",
        "nebuchadnezzar"
    ]
    
    # 3. Mnemónicos Estructurales de faed (NOTE B / KNOW HINT / Invariante 104)
    structural_tokens = [
        "NOTE B",
        "note b",
        "noteb",
        "NOTEB",
        "KNOW HINT",
        "know hint",
        "knowhint",
        "KNOWHINT",
        "NOTE B KNOW HINT",
        "KNOW HINT NOTE B",
        "FOR HERE EVEN SOVIET",
        "SOVIET",
        "soviet",
        "104",
        "-104",
        "26",
        "-16",
        "42",
        "higher than sqrt(-1)",
        "higher than sqrt -1"
    ]
    
    # 4. Etiquetas de SalPhaseIon
    core_labels = [
        "thispassword",
        "this password",
        "enter",
        "shabef",
        "anstoo"
    ]
    
    all_single_tokens = lucy_tokens + friend_tokens + structural_tokens
    
    for t in all_single_tokens:
        b_raw = t.encode('utf-8')
        b_lower = t.lower().encode('utf-8')
        b_upper = t.upper().encode('utf-8')
        
        for base in {b_raw, b_lower, b_upper}:
            cands.add(base)
            cands.add(base + b'\n')
            cands.add(hashlib.sha256(base).digest())
            cands.add(hashlib.sha256(base).hexdigest().encode('utf-8'))
            
            # Cruces con thispassword y enter
            for lbl in ["thispassword", "thispassword\n", "thispassword ", "enter\n"]:
                b_lbl = lbl.encode('utf-8')
                cands.add(b_lbl + base)
                cands.add(base + b_lbl)
                cands.add(b_lbl + b" " + base)
                
            # Cruces entre Lucy y Friends / Note B
            for st in structural_tokens[:6]:
                b_st = st.encode('utf-8')
                cands.add(base + b" " + b_st)
                cands.add(b_st + b" " + base)
                cands.add(base + b_st)

    return cands

def ejecutar_experimento_130():
    candidatos = generar_candidatos()
    print("==================================================================")
    print("EXPERIMENTO 130: ANÁLISIS DE ENTIDADES PÚBLICAS Y ESTRUCTURALES")
    print("==================================================================")
    print(f"Total de candidatos únicos de contraseña: {len(candidatos)}")
    
    evp_kdfs = [
        ('evp-sha256', hashlib.sha256),
        ('evp-md5', hashlib.md5),
        ('evp-sha1', hashlib.sha1),
        ('evp-sha512', hashlib.sha512)
    ]
    
    pbkdf_configs = [
        ('pbkdf2-1', 1),
        ('pbkdf2-1000', 1000)
    ]
    
    total_ops = len(candidatos) * (len(evp_kdfs) + len(pbkdf_configs)) * len(ORACULOS)
    print(f"Total de operaciones AES programadas: {total_ops:,}")
    print("------------------------------------------------------------------")
    
    hits: List[Dict] = []
    ops = 0
    
    for oraculo_nombre, ct_data in ORACULOS.items():
        salt = ct_data[8:16]
        for pwd in candidatos:
            # 1. Probar EVP KDFs
            for kdf_name, kdf_func in evp_kdfs:
                ops += 1
                key, iv = evp_bytes_to_key(pwd, salt, kdf_func)
                pt, ratio = intentar_descifrado(ct_data, key, iv)
                if pt:
                    hits.append({
                        'oraculo': oraculo_nombre,
                        'pwd': repr(pwd[:40]),
                        'kdf': kdf_name,
                        'ratio': ratio,
                        'plaintext': pt
                    })
                    print(f"🎯 [HIT EN {oraculo_nombre}] KDF: {kdf_name} | Ratio: {ratio:.2f} | Clave: {repr(pwd[:40])}")
                    print(f"   Texto: {pt}")
            
            # 2. Probar PBKDF2 KDFs
            for pb_name, iters in pbkdf_configs:
                ops += 1
                key, iv = pbkdf2_kdf(pwd, salt, iters=iters)
                pt, ratio = intentar_descifrado(ct_data, key, iv)
                if pt:
                    hits.append({
                        'oraculo': oraculo_nombre,
                        'pwd': repr(pwd[:40]),
                        'kdf': pb_name,
                        'ratio': ratio,
                        'plaintext': pt
                    })
                    print(f"🎯 [HIT EN {oraculo_nombre}] KDF: {pb_name} | Ratio: {ratio:.2f} | Clave: {repr(pwd[:40])}")
                    print(f"   Texto: {pt}")
                    
    print("------------------------------------------------------------------")
    print(f"Operaciones AES ejecutadas: {ops:,}")
    print(f"Hits legítimos encontrados: {len(hits)}")
    print("==================================================================")
    
    return hits, ops

if __name__ == "__main__":
    ejecutar_experimento_130()

