"""
EXPERIMENTO 131: Ensamblaje 'shabef' (SHA-256 Before) sobre salph_inner
Siguiendo la Regla de Oro Probada de las Fases 2, 3 y 3.2:
Passphrase = hex(sha256(preimagen))
Protocolo de Calidad Rigurosa / Strict Compliance / GSMG.IO 5 BTC Puzzle
"""

import os
import sys
import json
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

# 1. Componentes atómicos de SalPhaseIon
PIEZAS_SALPH = {
    "msl": [
        "6108766549978798108108736759668",
        "matrixsumlist"
    ],
    "lwbac": [
        "ciaobellao",
        "ciao bella o",
        "theone",
        "lastwordsbeforearchichoice"
    ],
    "thispw": [
        "thispassword",
        "this password"
    ],
    "enter": [
        "enter"
    ],
    "ybp": [
        "210555",
        "555210",
        "2669",
        "6926",
        "4582",
        "8245",
        "bgfceabbaebhhffcci",
        "765"
    ],
    "faed_cmds": [
        "POINT TO YIN",
        "KNOW HINT",
        "NOTE B",
        "FOR HERE EVEN SOVIET",
        "bbaebhhffcci",
        "point to yin"
    ],
    "extremos": [
        "our first hint is your last command",
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "HASHTHETEXT",
        "anstoo"
    ]
}

def generar_preimagenes() -> Set[str]:
    preimgs: Set[str] = set()
    
    # Todas las individuales
    for cat, lista in PIEZAS_SALPH.items():
        for item in lista:
            preimgs.add(item)
            preimgs.add(item.lower())
            preimgs.add(item.upper())
            
    # Pares de piezas de SalPhaseIon
    # Especial atención a: thispassword + X, X + thispassword, enter + X, etc.
    nucleares = PIEZAS_SALPH["thispw"] + PIEZAS_SALPH["enter"] + PIEZAS_SALPH["lwbac"] + PIEZAS_SALPH["msl"]
    resto = PIEZAS_SALPH["ybp"] + PIEZAS_SALPH["faed_cmds"] + PIEZAS_SALPH["extremos"]
    
    for a in nucleares:
        for b in resto:
            for sep in ["", " ", "\n", ":"]:
                preimgs.add(f"{a}{sep}{b}")
                preimgs.add(f"{b}{sep}{a}")

    # Cruce de Extremos: Primer Hint x Último Comando
    p1_hints = [
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface"
    ]
    last_cmds = [
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "HASHTHETEXT"
    ]
    for h in p1_hints:
        for c in last_cmds:
            for sep in ["", " ", "\n", ":"]:
                preimgs.add(f"{h}{sep}{c}")
                preimgs.add(f"{c}{sep}{h}")
                # Agregando anstoo
                preimgs.add(f"{h}{sep}{c}{sep}anstoo")
                preimgs.add(f"{c}{sep}{h}{sep}anstoo")

    # Triples canónicos de SalPhaseIon:
    # matrixsumlist + lastwordsbeforearchichoice + thispassword
    for m in PIEZAS_SALPH["msl"]:
        for l in ["ciaobellao"]:
            for t in ["thispassword"]:
                for sep in ["", " "]:
                    preimgs.add(f"{m}{sep}{l}{sep}{t}")
                    preimgs.add(f"{t}{sep}{m}{sep}{l}")
                    preimgs.add(f"{l}{sep}{m}{sep}{t}")

    return preimgs

def ejecutar_experimento_131():
    preimagenes = generar_preimagenes()
    print("==================================================================")
    print("EXPERIMENTO 131: ENSAMBLAJE 'SHABEF' (SHA-256 BEFORE) SOBRE SALPH")
    print("==================================================================")
    print(f"Total de preimágenes generadas: {len(preimagenes)}")
    
    # Para cada preimagen, generamos la clave canónica que OpenSSL espera:
    # 1. hex(sha256(preimagen)) -> 64 chars hex (LA REGLA DE LAS FASES 2, 3 Y 3.2)
    # 2. raw sha256(preimagen) -> 32 bytes
    # 3. preimagen literal
    candidatos_passwords: Set[bytes] = set()
    for p in preimagenes:
        b_p = p.encode('utf-8')
        # Regla de oro de OpenSSL en este puzzle:
        h_hex = hashlib.sha256(b_p).hexdigest().encode('utf-8')
        candidatos_passwords.add(h_hex)
        candidatos_passwords.add(hashlib.sha256(b_p).digest())
        candidatos_passwords.add(b_p)
        candidatos_passwords.add(b_p + b'\n')
        
    print(f"Total de contraseñas AES a evaluar: {len(candidatos_passwords)}")
    
    kdfs = [
        ('sha256', hashlib.sha256),
        ('md5', hashlib.md5)
    ]
    
    total_ops = len(candidatos_passwords) * len(kdfs) * len(ORACULOS)
    print(f"Total de operaciones AES programadas: {total_ops:,}")
    print("------------------------------------------------------------------")
    
    hits: List[Dict] = []
    ops = 0
    
    for oraculo_nombre, ct_data in ORACULOS.items():
        for pwd in candidatos_passwords:
            for kdf_name, kdf_func in kdfs:
                ops += 1
                pt, ratio = intentar_descifrado(ct_data, pwd, kdf_func)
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
                    
    print("------------------------------------------------------------------")
    print(f"Operaciones AES ejecutadas: {ops:,}")
    print(f"Hits legítimos encontrados: {len(hits)}")
    print("==================================================================")
    
    return hits, ops

if __name__ == "__main__":
    ejecutar_experimento_131()

