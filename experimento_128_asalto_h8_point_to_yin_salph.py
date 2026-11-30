"""
EXPERIMENTO 128: Asalto Criptográfico Focalizado sobre 'salph_inner'
Aplicación de la Involución H8, Directrices 'POINT TO YIN', Ancla #FEFEFE y Fórmulas Rectoras.
Protocolo de Calidad Rigurosa / Strict Compliance / GSMG.IO 5 BTC Puzzle
"""

import os
import sys
import base64
import hashlib
from typing import Dict, List, Tuple, Set
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Cargar Oráculos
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

# 2. Involución H8
def h8_byte_transform(b: bytes) -> bytes:
    """Invierte los bits de cada byte y luego invierte el orden de la secuencia."""
    rev_bits = [int(f'{byte:08b}'[::-1], 2) for byte in b]
    return bytes(rev_bits[::-1])

def bit_reverse_only(b: bytes) -> bytes:
    """Solo invierte los bits dentro de cada byte sin invertir el orden."""
    return bytes(int(f'{byte:08b}'[::-1], 2) for byte in b)

# 3. KDFs y Descifrado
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
                if ratio >= 0.65:
                    return clean, ratio
    except Exception:
        pass
    return b'', 0.0

# 4. Generación Sistemática de Candidatos Nucleares
def construir_candidatos() -> Set[bytes]:
    cands: Set[bytes] = set()
    
    # A. Textos base derivados de POINT TO YIN y #FEFEFE
    textos_yin_fefefe = [
        # Directrices literales
        "POINT TO YIN",
        "POINTTOYIN",
        "point to yin",
        "pointtoyin",
        "POITO YIN",
        "POITOYIN",
        "YIN",
        "yin",
        
        # Caracteres de faed en POINT TO YIN (pos 152..164)
        "gadfbdiagefc",
        "gadfbdiag",
        "efc",
        
        # Celda #FEFEFE y coordenadas (7, 4) / col-major 64 / spiral 163
        "FEFEFE",
        "fefefe",
        "#FEFEFE",
        "#fefefe",
        "254",
        "254254254",
        "163",
        "step163",
        "cell163",
        "7,4",
        "74",
        "82",       # Puntero Azul
        "45",       # Puntero Amarillo
        "8245",
        "4582",
        
        # 12 Azules de dbbi (Yin)
        "bbaebhhffcci",
        "69",       # Suma valores
        "555",      # Suma primos
        "69555",
        "55569",
        
        # Semillas con inversión de bit en #FEFEFE
        "theseedisplanted",
        "gsmg.io/theseedisplanted",
        "theseedisplatfed",
        "gsmg.io/theseedisplatfed",
        "theseedispla~ted",
        
        # Directrices complementarias
        "KNOW HINT",
        "NOTE B",
        "FOR HERE EVEN SOVIET",
        "BIT HERE REVERSE",
        "BIT REVERSE",
        "REVERSE",
        "thispassword",
        "enter",
        "HASHTHETEXT",
        "ciaobellao",
        "matrixsumlist",
        "6108766549978798108108736759668",
        "765",
        
        # Frases compuestas lógicas
        "POINT TO YIN FEFEFE",
        "POINT TO YIN 163",
        "POINT TO YIN 82",
        "thispassword POINT TO YIN",
        "thispassword bbaebhhffcci",
        "thispassword 82",
        "thispassword fefefe",
        "thispassword\nPOINT TO YIN",
        "thispassword\nbbaebhhffcci",
        "thispassword\nfefefe",
        "bbaebhhffcci fefefe",
        "bbaebhhffcci 163",
        "salvation",
        "SalPhaseIon"
    ]
    
    for t in textos_yin_fefefe:
        b_raw = t.encode('utf-8')
        b_strip = t.strip().encode('utf-8')
        b_lower = t.lower().encode('utf-8')
        b_upper = t.upper().encode('utf-8')
        
        for base in {b_raw, b_strip, b_lower, b_upper}:
            cands.add(base)
            cands.add(base + b'\n')
            
            # Formas Hash SHA-256 (shabef)
            h_raw = hashlib.sha256(base).digest()
            h_hex = hashlib.sha256(base).hexdigest().encode('utf-8')
            cands.add(h_raw)
            cands.add(h_hex)
            
            # Involución H8 sobre texto plano y sobre hash
            cands.add(h8_byte_transform(base))
            cands.add(bit_reverse_only(base))
            cands.add(h8_byte_transform(h_raw))
            cands.add(h8_byte_transform(h_hex))
    
    # B. Cruce de thispassword con Involución H8 de todos los candidatos de yellowblueprimes
    import json
    try:
        with open('puzzles/gsmg_5btc/candidatos_yellowblueprimes.json', 'r', encoding='utf-8') as f:
            ybp_list = json.load(f)
        for ybp in ybp_list:
            v_bytes = ybp['valor'].encode('utf-8')
            cands.add(v_bytes)
            cands.add(h8_byte_transform(v_bytes))
            cands.add(b"thispassword" + v_bytes)
            cands.add(b"thispassword " + v_bytes)
            cands.add(b"thispassword\n" + v_bytes)
            cands.add(b"thispassword" + h8_byte_transform(v_bytes))
            cands.add(v_bytes + b"thispassword")
    except Exception as e:
        print("Aviso al cargar ybp_list:", e)

    return cands

def ejecutar_experimento_128():
    candidatos = construir_candidatos()
    print("==================================================================")
    print("EXPERIMENTO 128: ASALTO H8 + POINT TO YIN / #FEFEFE SOBRE SALPH_INNER")
    print("==================================================================")
    print(f"Total de claves candidatas generadas: {len(candidatos)}")
    
    kdfs = [
        ('sha256', hashlib.sha256),
        ('md5', hashlib.md5),
        ('sha1', hashlib.sha1),
        ('sha512', hashlib.sha512)
    ]
    
    total_operaciones = len(candidatos) * len(kdfs) * len(ORACULOS)
    print(f"Total de operaciones AES programadas: {total_operaciones:,}")
    print("------------------------------------------------------------------")
    
    hits: List[Dict] = []
    ops = 0
    
    for oraculo_nombre, ct_data in ORACULOS.items():
        for pwd in candidatos:
            for kdf_name, kdf_func in kdfs:
                ops += 1
                pt, ratio = intentar_descifrado(ct_data, pwd, kdf_func)
                if pt:
                    hits.append({
                        'oraculo': oraculo_nombre,
                        'pwd_repr': repr(pwd[:40]),
                        'kdf': kdf_name,
                        'ratio': ratio,
                        'len_pt': len(pt),
                        'plaintext': pt
                    })
                    print(f"🎯 [HIT VÁLIDO EN {oraculo_nombre}] KDF: {kdf_name} | Ratio: {ratio:.2f} | Longitud: {len(pt)} bytes")
                    print(f"   Clave: {repr(pwd[:40])}")
                    print(f"   Texto: {pt}")
                    print("="*60)
    
    print("------------------------------------------------------------------")
    print(f"Operaciones ejecutadas: {ops:,}")
    print(f"Hits legítimos encontrados: {len(hits)}")
    print("==================================================================")
    
    return hits, ops

if __name__ == "__main__":
    hits, ops = ejecutar_experimento_128()

