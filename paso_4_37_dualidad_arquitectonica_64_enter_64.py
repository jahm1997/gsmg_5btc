# -*- coding: utf-8 -*-
"""
Paso 4.37: La Dualidad Arquitectónica 64B + enter + 64B de los Candados Quinales:
Separación Yin/Yang, Claves de Bloque Independientes y el Descifrado de SalPhaseIon
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - Control 1: ct_phase2.txt con sha256("causality") -> racha 648 OK
  - Control 2: ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Control 3: Assert analítico de la partición 64 + 64 = 128 Base64 en ambos candados
  - Control 4: Assert analítico de decodificación de abba2 a b'enter' (40 bits)
  - Control 5: Assert de reconstrucción de ct_salphaseion.txt (96 bytes, salt 3ab585348552415d) -> OK
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

t0 = time.time()

# 1. Cargar candados auténticos
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

# 2. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Control 1
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

# Control 2
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

# Control 3: Partición 64 + 64 = 128 Base64 en ambos candados
salph_part1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
salph_part2 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
assert len(salph_part1) == 64
assert len(salph_part2) == 64
assert base64.b64decode(salph_part1 + salph_part2) == ct_salph

p32_part1 = "U2FsdGVkX1+0Wl49gnWTyiimluu7V3+vl7st0gUt9sWDzNLxDmlPMsDSiuW2a46z"
p32_part2 = "gKlIi8aaqY5gpJPPEzW1n9n3/26qs4zstWtPKF8Zs/BTNN4IiEh4qu18mdC0NAv4"
assert len(p32_part1) == 64
assert len(p32_part2) == 64
assert base64.b64decode(p32_part1 + p32_part2) == ct_p32
print(f"  [CONTROL 3] Invariante arquitectónico verificado: ambos candados se dividen en 64 + 64 chars Base64")

# Control 4: Decodificación de abba2
abba2 = "abbaabababbabbbaabbbabaaabbaabababbbaaba"
b_bits = "".join('0' if c == 'a' else '1' for c in abba2)
assert len(b_bits) == 40
bytes_enter = bytes(int(b_bits[i:i+8], 2) for i in range(0, 40, 8))
assert bytes_enter == b"enter"
print(f"  [CONTROL 4] abba2 decodificado a b'enter' (40 bits == 5 bytes exactos)")

# Control 5: Reconstrucción de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# Función de descifrado OpenSSL con -nopad para extraer plaintext crudo
def evp_openssl_bytes(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i: h.update(d_i)
        h.update(passphrase); h.update(salt)
        d_i = h.digest(); d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def decrypt_cbc_raw(ct_bytes: bytes, salt: bytes, passphrase: bytes, md='sha256'):
    try:
        k, iv = evp_openssl_bytes(passphrase, salt, md=md)
        cipher = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend())
        dec = cipher.decryptor()
        return dec.update(ct_bytes) + dec.finalize()
    except Exception:
        return None

# Part 1 cruda de salphaseion (48 bytes: 16 cabecera + 32 ciphertext)
raw_salph_p1 = base64.b64decode(salph_part1)
salt_salph = raw_salph_p1[8:16]
ct_salph_p1 = raw_salph_p1[16:] # 32 bytes

# 3. Construcción del Espacio de Claves Multi-Línea y Partición
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: MULTI-LÍNEA, ENCADENAMIENTO ENTER Y PREIMÁGENES")
print("=" * 80)

candidatos_base = set()
buffers_32_eval = set()

def add_cand(c):
    if c is None: return
    if isinstance(c, bytes):
        if len(c) == 32: buffers_32_eval.add(c)
        try: c_str = c.decode('ascii', errors='ignore').strip()
        except Exception: c_str = ""
    else:
        c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

# Preimágenes fundamentales de First Hint
hints = [
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted",
    "479484",
    "ourfirsthintisyourlastcommand",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
]

# Comandos de Last Command
commands = [
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "HASHTHETEXT",
    "89727c59cf629cb1dbab589a19d212eb76aa23b49cf525389f4ebc8cb5fce9a1",
    "reinsertingtheprimebasics",
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
]

# Respuestas de anstoo
answers = [
    "causality",
    "ciaobellao",
    "yinyang",
    "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf",
    "salvation",
]

# 1. Separadores entre comandos simulando enter
separators = ["\n", "\r\n", " ", "", "_", ":"]

# Generación de candidatos multi-línea
for h in hints:
    for c in commands:
        for sep in separators:
            # Entrada de 2 líneas
            add_cand(f"{h}{sep}{c}")
            add_cand(f"{c}{sep}{h}")
            
            # Con prefijo thispassword
            add_cand(f"thispassword{sep}{h}{sep}{c}")
            add_cand(f"thispassword{sep}{c}")

for h in hints:
    for a in answers:
        for sep in separators:
            add_cand(f"{h}{sep}{a}")
            add_cand(f"{a}{sep}{h}")

for c in commands:
    for a in answers:
        for sep in separators:
            add_cand(f"{c}{sep}{a}")
            add_cand(f"{a}{sep}{c}")

for h in hints:
    for c in commands:
        for a in answers:
            for sep in ["\n", " ", "_"]:
                add_cand(f"{h}{sep}{c}{sep}{a}")
                add_cand(f"thispassword{sep}{h}{sep}{c}{sep}{a}")

print(f"Total candidatos base generados: {len(candidatos_base)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (PKCS#7 + -nopad + SECP256K1)")
print("=" * 80)

resultados = {
    "paso": "4.37",
    "descripcion": "La Dualidad Arquitectónica 64B + enter + 64B y Descifrado Asimétrico",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": 0,
    "total_evaluaciones_nopad": 0,
    "total_evaluaciones_secp": 0,
    "secp_hits_directos": 0,
    "hits_salphaseion": 0,
    "hits_p32": 0,
    "hits_cosmic": 0,
    "detalle_secp_hits": [],
    "detalle_hits_salphaseion": [],
    "detalle_hits_p32": [],
    "detalle_hits_cosmic": []
}

candados_eval = [
    ("ct_salphaseion.txt", ct_salph),
    ("ct_p32_trailing.txt", ct_p32),
    ("ct_cosmic.txt", ct_cosmic),
]

for cand in candidatos_base:
    b_cand = cand.encode('utf-8') if isinstance(cand, str) else cand
    
    passphrases_eval = [
        hashlib.sha256(b_cand).hexdigest().encode("ascii"),          # Ley shabef canónica (hex minúscula)
        hashlib.sha256(b_cand).digest(),                             # sha256 bytes crudos
        hashlib.sha256(hashlib.sha256(b_cand).digest()).hexdigest().encode("ascii"), # doble sha256 hex
        b_cand,                                                      # Crudo directo
    ]
    
    for pw in passphrases_eval:
        # A. Evaluación estándar en los 3 candados
        for c_name, c_bytes in candados_eval:
            for md in ["sha256", "md5"]:
                resultados["total_evaluaciones_openssl"] += 1
                res = evaluar_candidato_aes(c_bytes, pw, md=md)
                if res is not None:
                    racha = res.get("racha", 0)
                    if racha >= 16:
                        print(f"  🚨 ¡HIT OPENSSL en {c_name}! md={md}, racha={racha}")
                        hit_info = {
                            "candado": c_name,
                            "md": md,
                            "racha": racha,
                            "pw": pw.decode('latin-1', errors='ignore')[:64],
                            "plain_snippet": res.get("plain", b"")[:64].decode('latin-1', errors='ignore')
                        }
                        if c_name == "ct_salphaseion.txt":
                            resultados["hits_salphaseion"] += 1
                            resultados["detalle_hits_salphaseion"].append(hit_info)
                        elif c_name == "ct_p32_trailing.txt":
                            resultados["hits_p32"] += 1
                            resultados["detalle_hits_p32"].append(hit_info)
                        elif c_name == "ct_cosmic.txt":
                            resultados["hits_cosmic"] += 1
                            resultados["detalle_hits_cosmic"].append(hit_info)

        # B. Evaluación -nopad sobre Part 1 de salphaseion (32 bytes de ciphertext)
        for md in ["sha256", "md5"]:
            resultados["total_evaluaciones_nopad"] += 1
            pt_p1 = decrypt_cbc_raw(ct_salph_p1, salt_salph, pw, md=md)
            if pt_p1 and len(pt_p1) == 32:
                # Comprobar si pt_p1 es una clave privada SECP256K1 de HALF o LUCY
                resultados["total_evaluaciones_secp"] += 1
                is_hit, label = check_secp256k1_privkey(pt_p1)
                if is_hit:
                    print(f"  🚨 ¡BINGO SECP256K1 EN PT_P1 (-nopad)!: {label}")
                    resultados["secp_hits_directos"] += 1
                    resultados["detalle_secp_hits"].append({"tipo": "pt_p1_nopad", "target": label, "pw": str(cand)[:64]})
                
                # Comprobar racha imprimible
                printable_cnt = sum(1 for b in pt_p1 if 32 <= b <= 126)
                if printable_cnt >= 24:
                    print(f"  🚨 ¡TEXTO LEGIBLE EN PT_P1 (-nopad)!: {pt_p1}")
                    resultados["hits_salphaseion"] += 1
                    resultados["detalle_hits_salphaseion"].append({"tipo": "pt_p1_ascii", "val": pt_p1.decode('latin-1', errors='ignore')})

t1 = time.time()
resultados["tiempo_segundos"] = round(t1 - t0, 2)

print("\n" + "=" * 80)
print("4. RESUMEN DE EJECUCIÓN PASO 4.37")
print("=" * 80)
print(f"  Tiempo total: {resultados['tiempo_segundos']} s")
print(f"  Candidatos base evaluados: {resultados['total_candidatos_base']}")
print(f"  Evaluaciones OpenSSL estándar: {resultados['total_evaluaciones_openssl']}")
print(f"  Evaluaciones -nopad sobre Part 1: {resultados['total_evaluaciones_nopad']}")
print(f"  Evaluaciones SECP256K1: {resultados['total_evaluaciones_secp']}")
print(f"  Hits en ct_salphaseion.txt: {resultados['hits_salphaseion']}")
print(f"  Hits en ct_p32_trailing.txt: {resultados['hits_p32']}")
print(f"  Hits en ct_cosmic.txt: {resultados['hits_cosmic']}")
print(f"  Hits SECP256K1 directos: {resultados['secp_hits_directos']}")

out_file = BASE_DIR / "paso_4_37_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en {out_file.name}")
