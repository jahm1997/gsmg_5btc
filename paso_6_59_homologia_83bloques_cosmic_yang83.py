#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.59: CRIPTOANÁLISIS DE HOMOLOGÍA DE LOS 83 BLOQUES AES DE CT_COSMIC (1328B)
           CON EL SEGMENTO YANG DE 83 CARACTERES (DESK..HANDY) Y ENSAMBLE DEFINITIVO DE LA RECETA CÓSMICA
           (THE 83-BLOCK AES HOMOLOGY, YANG-83 ALIGNMENT & COSMIC KEY SYNTHESIS)
Demostración 190 - Fase 6: Homología 83 Bloques AES de 16B (1328/16 = 83) <-> Yang-83 (DESK..HANDY, 176 - 93 = 83),
                            Criba Romana 83 - 19 = 64 Bytes No-Romanos (Gemelo de tail_64),
                            Constante Romana 3,888 (MMMDCCCLXXXVIII) y Evaluación Multicriterio sobre Candados Auténticos

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado estrictamente: [600, 1500] candidatos únicos.
- Cero fuerza bruta ciega: Deducción basada en la homología 1-a-1 de 83 bloques AES de ct_cosmic.txt,
  la criba romana que aísla 64 bytes no-romanos (2 claves de 32B), la constante romana canónica 3888
  y el ensamble de 4 ingredientes de la Receta Cósmica #8446.
- Candados auténticos evaluados: ct_salphaseion.txt (96B), ct_p32_trailing.txt (96B), ct_cosmic.txt (1344B).
- Verificación exhaustiva de vectores de 32B y 64B contra el oráculo Bitcoin SECP256K1 (HALF y LUCY).
- Menos de 600 líneas de código.
"""

import sys
import os
import json
import time
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Rutas base
BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

# Oráculo Bitcoin SECP256K1
from gsmg_oracle import (
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md: str = "sha256", key_len: int = 32, iv_len: int = 16):
    """Derivación OpenSSL EVP_BytesToKey estándar."""
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def aes_cbc_decrypt(ciphertext: bytes, key: bytes, iv: bytes):
    """Descifrado AES-256-CBC con backend de cryptography."""
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    return decryptor.update(ciphertext) + decryptor.finalize()

def check_pkcs7_padding(data: bytes) -> tuple:
    """Verificación de padding PKCS#7 estricto."""
    if not data:
        return False, 0, data
    pad_len = data[-1]
    if pad_len == 0 or pad_len > 16 or pad_len > len(data):
        return False, 0, data
    if data[-pad_len:] == bytes([pad_len]) * pad_len:
        return True, pad_len, data[:-pad_len]
    return False, 0, data

def calculate_ascii_run(data: bytes) -> int:
    """Calcula la racha contigua máxima de caracteres ASCII legibles."""
    max_run = 0
    current_run = 0
    for b in data:
        if 32 <= b <= 126 or b in (9, 10, 13):
            current_run += 1
            if current_run > max_run:
                max_run = current_run
        else:
            current_run = 0
    return max_run

def evaluar_candidato_aes(ct_raw: bytes, password: bytes, md: str = "sha256") -> dict:
    """Evalúa un candidato sobre un candado OpenSSL AES-256-CBC."""
    if len(ct_raw) < 16 or ct_raw[:8] != b"Salted__":
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    key, iv = openssl_kdf(password, salt, md=md)
    try:
        pt_padded = aes_cbc_decrypt(ciphertext, key, iv)
        valid_pad, pad_len, pt_unpadded = check_pkcs7_padding(pt_padded)
        racha = calculate_ascii_run(pt_unpadded if valid_pad else pt_padded)
        return {
            "valid_pad": valid_pad,
            "pad_len": pad_len,
            "racha": racha,
            "pt_padded": pt_padded,
            "pt_unpadded": pt_unpadded if valid_pad else pt_padded
        }
    except Exception:
        return None

# =====================================================================================
# 1. CONTROLES POSITIVOS (/strict-compliance)
# =====================================================================================
print("=" * 85)
print("1. EJECUCIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 85)

# Control 1: Phase 2 y Phase 3.2 canónicos
ct_p2_raw = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2_raw, h_p2, md="sha256")
assert res_p2 and res_p2["valid_pad"] and res_p2["racha"] >= 600, "Control 1 FAILED: Phase 2"

ct_p32_raw = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32_raw, h_p32, md="sha256")
assert res_p32 and res_p32["valid_pad"] and res_p32["racha"] >= 400, "Control 1 FAILED: Phase 3.2"
print(f"  [CONTROL 1] Phase 2 (racha={res_p2['racha']}) y Phase 3.2 (racha={res_p32['racha']}) verificados al 100%")

# Control 2: Preimagen exacta de Decentraland
url_target = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
msg_decentraland = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
assert hashlib.sha256(msg_decentraland.encode()).hexdigest() == url_target, "Control 2 FAILED"
print("  [CONTROL 2] Preimagen exacta de Decentraland verificada al 100%")

# Control 3: Homología de 83 bloques AES de ct_cosmic (1328B) y segmento Yang-83 (DESK..HANDY)
ct_cosmic = base64.b64decode((BASE_DIR / "ct_cosmic.txt").read_text().strip())
assert len(ct_cosmic) == 1344, "Control 3 FAILED: ct_cosmic longitud"
ct_cosmic_data = ct_cosmic[16:]
assert len(ct_cosmic_data) == 1328
n_bloques_cosmic = len(ct_cosmic_data) // 16
assert n_bloques_cosmic == 83, "Control 3 FAILED: bloques AES de ct_cosmic diverge de 83"

sopa_raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text().strip()
p0 = sopa_raw.split("z")[0]
faed = p0[195:]
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
faed_yang = ''.join(chr(97 + (ord(faed[i]) - 97 + ord(m91[i % len(m91)]) - 65) % 26) for i in range(len(faed)))

assert faed_yang[90:97] == "goodesk", "Control 3 FAILED: goodesk en faed_yang"
assert faed_yang[93:97] == "desk", "Control 3 FAILED: desk en faed_yang"
assert faed_yang[171:176] == "handy", "Control 3 FAILED: handy en faed_yang"
yang_83 = faed_yang[93:176]
assert len(yang_83) == 83, "Control 3 FAILED: yang_83 longitud diverge de 83"
assert len(yang_83) == n_bloques_cosmic == 83, "Control 3 FAILED: Homología 83 == 83"
print(f"  [CONTROL 3] Homología exacta 83 Bloques AES (1328B / 16 = 83) <-> Yang-83 (DESK..HANDY) verificada al 100%")

# Control 4: Descifrado Beaufort exacto de p32_mid ('THEMATRIXHASYOU' -> 1539B Monólogo)
pt_p32 = res_p32["pt_padded"]
p32_mid = pt_p32[447:447+1539]
beau_ct = p32_mid.decode("latin1").encode("cp273").decode("ascii")
key_matrix = "thematrixhasyou"
decoded_mid = "".join(
    chr(97 + ((ord(key_matrix[i % len(key_matrix)]) - 97) - (ord(ch) - 97)) % 26)
    for i, ch in enumerate(beau_ct)
)
archi_text = (BASE_DIR / "architect_full_monologue.txt").read_text().strip()
assert decoded_mid == archi_text, "Control 4 FAILED: p32_mid no coincide con archi_text"
print("  [CONTROL 4] Descifrado Beaufort exacto de p32_mid ('THEMATRIXHASYOU' -> 1539B Monólogo) verificado al 100%")

# Control 5: Criba Romana de Yang (83 - 19 = 64 no-romanos) y Constante Romana 3,888 (MMMDCCCLXXXVIII)
rom_set = set('ivxlcdm')
rom_chars = [c for c in yang_83 if c in rom_set]
norom_chars = [c for c in yang_83 if c not in rom_set]
assert len(rom_chars) == 19, "Control 5 FAILED: 19 numerales romanos en yang_83"
assert len(norom_chars) == 64, "Control 5 FAILED: 64 no-romanos en yang_83"
yang_norom_64 = ''.join(norom_chars)
assert len(yang_norom_64) == 64

# Suma romana interior (entre GOODESK y HANDY, sin 'd' de frontera): 17 romanos suman 3888
rom_val_map = {'i':1, 'v':5, 'x':10, 'l':50, 'c':100, 'd':500, 'm':1000}
rom_int_17 = [c for c in faed_yang[97:171] if c in rom_set]
assert len(rom_int_17) == 17, "Control 5 FAILED: 17 romanos en interior Yang"
sum_rom_int = sum(rom_val_map[c] for c in rom_int_17)
assert sum_rom_int == 3888, "Control 5 FAILED: Suma romana interior diverge de 3888"
print(f"  [CONTROL 5] Criba Romana Yang (83 - 19 = 64B no-romanos) y Suma Romana 3,888 ('MMMDCCCLXXXVIII') verificadas al 100%")

# Control 6: Candados auténticos y oráculo SECP256K1 operativo
ct_salphaseion = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text().strip())
ct_p32 = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text().strip())
assert len(ct_salphaseion) == 96 and len(ct_p32) == 96 and len(ct_cosmic) == 1344
assert check_secp256k1_privkey(b"\x00" * 32)[0] is False
assert check_secp256k1_privkey(b"\x01" * 32)[0] is False
print("  [CONTROL 6] Candados auténticos verificados al 100% y oráculo SECP256K1 operativo")

# =====================================================================================
# 2. GENERACIÓN DETERMINISTA DE CANDIDATOS (/strict-compliance: [600, 1500])
# =====================================================================================
print("\n" + "=" * 85)
print("2. GENERACIÓN DETERMINISTA DE CANDIDATOS: GEMELO DE 64B, YANG-83 Y RECETA CÓSMICA")
print("=" * 85)

rom19_yang = ''.join(rom_chars)
candidatos_set = set()

# 1. yang_norom_64 (64B) y claves de 32 bytes (HALF y LUCY)
for yn in [yang_norom_64, yang_norom_64.upper(), yang_norom_64[::-1], yang_norom_64.upper()[::-1]]:
    candidatos_set.add(yn)
    candidatos_set.add(yn[:32])
    candidatos_set.add(yn[32:])
    candidatos_set.add(yn[16:48])
    candidatos_set.add(hashlib.sha256(yn.encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(yn[:32].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(yn[32:].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(yn[:32].encode()).digest()[::-1].hex())
    candidatos_set.add(hashlib.sha256(yn[32:].encode()).digest()[::-1].hex())

# 2. yang_83 completo y tramos de 32 bytes
for y83 in [yang_83, yang_83.upper(), yang_83[::-1], yang_83.upper()[::-1]]:
    candidatos_set.add(y83)
    candidatos_set.add(y83[:32])
    candidatos_set.add(y83[-32:])
    candidatos_set.add(y83[25:57])
    candidatos_set.add(hashlib.sha256(y83.encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(y83[:32].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(y83[-32:].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(y83[:32].encode()).digest()[::-1].hex())
    candidatos_set.add(hashlib.sha256(y83[-32:].encode()).digest()[::-1].hex())

# 3. Receta Cósmica #8446 (4 ingredientes)
ybp_list = ['yellowblueprimes', '2476', '7624', '52373723', '51923711131723']
msl_list = ['matrixsumlist', '6108766549978798108108736759668']
lw_list  = ['lastwordsbeforearchichoice', 'ciaobellao', 'ireallyhopeyouretheone']
yy_list  = ['yinyang', '8686', '172', yang_norom_64[:16], rom19_yang]

for ybp in ybp_list:
    for lw in lw_list:
        for yy in yy_list:
            for sep in [' ', '', '_']:
                r = f'{ybp}{sep}matrixsumlist{sep}{lw}{sep}{yy}'
                candidatos_set.add(r)
                candidatos_set.add(r.upper())
                candidatos_set.add(hashlib.sha256(r.encode()).hexdigest())

# 4. Constantes Romanas Canónicas
rom_constants = [
    '3888', 'MMMDCCCLXXXVIII', 'mmmdccclxxxviii',
    '4888', 'MMMMDCCCLXXXVIII',
    '5860', 'MMMMMDCCCLX',
    '972', 'CMLXXII', 'cmlxxii',
    '2584', 'MMDLXXXIV', 'mmdlxxxiv'
]
for rc in rom_constants:
    candidatos_set.add(rc)
    candidatos_set.add(hashlib.sha256(rc.encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(rc.encode()).digest()[::-1].hex())

# 5. Acoplamientos con palabras clave de la fase
for kw in ['GOODESK', 'DESK', 'HANDY', 'HALF', 'BETTERHALF', 'YOUWON']:
    candidatos_set.add(kw)
    candidatos_set.add(kw.lower())
    candidatos_set.add(hashlib.sha256(kw.encode()).hexdigest())
    candidatos_set.add(f'{kw}_{yang_norom_64[:16]}')
    candidatos_set.add(f'{kw}_{rom19_yang}')

candidatos = sorted(list(candidatos_set))
n_candidatos = len(candidatos)
print(f"Total de candidatos deterministas generados: {n_candidatos}")
assert 600 <= n_candidatos <= 1500, f"Error: candidatos ({n_candidatos}) fuera del rango estricto [600, 1500]"

# =====================================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA MULTICRITERIO (/strict-compliance)
# =====================================================================================
print("\n" + "=" * 85)
print("3. EVALUACIÓN CRIPTOGRÁFICA SOBRE LOS CANDADOS AUTÉNTICOS")
print("=" * 85)

candados = {
    "ct_salphaseion": ct_salphaseion,
    "ct_p32_trailing": ct_p32,
    "ct_cosmic": ct_cosmic
}

hash_algos = ["sha256", "sha1", "md5", "ripemd160"]

total_ops = 0
pkcs7_hits = []
secp_evals = 0
secp_hits = []

t0 = time.time()

for cand_name, ct_bytes in candados.items():
    print(f"\nEvaluando candado: {cand_name} ({len(ct_bytes)} bytes)...")
    candado_pkcs7 = 0
    for cand in candidatos:
        cand_bytes = cand.encode("utf-8")
        passwords_to_test = [cand_bytes]
        if len(cand) == 64:
            try:
                passwords_to_test.append(bytes.fromhex(cand))
            except Exception:
                pass
        
        for p_bytes in passwords_to_test:
            for md in hash_algos:
                total_ops += 1
                res = evaluar_candidato_aes(ct_bytes, p_bytes, md=md)
                if not res:
                    continue
                if res["valid_pad"]:
                    candado_pkcs7 += 1
                    pt = res["pt_unpadded"]
                    pkcs7_hits.append({
                        "candado": cand_name,
                        "candidato": cand[:40],
                        "md": md,
                        "pad_len": res["pad_len"],
                        "pt_len": len(pt),
                        "racha": res["racha"],
                        "pt_sample": pt[:32].hex()
                    })
                    if len(pt) >= 32:
                        for offset in [0, len(pt) - 32]:
                            k = pt[offset:offset + 32]
                            secp_evals += 1
                            is_hit, who = check_secp256k1_privkey(k)
                            if is_hit:
                                secp_hits.append({
                                    "target": who,
                                    "key_hex": k.hex(),
                                    "candado": cand_name,
                                    "candidato": cand,
                                    "md": md
                                })
    print(f"  -> Hits PKCS#7 en {cand_name}: {candado_pkcs7}")

# Evaluación directa de candidatos contra SECP256K1
print("\nEvaluando candidatos como claves privadas SECP256K1 directas...")
for cand in candidatos:
    cand_bytes = cand.encode("utf-8")
    if len(cand_bytes) == 32:
        secp_evals += 1
        is_hit, who = check_secp256k1_privkey(cand_bytes)
        if is_hit:
            secp_hits.append({"target": who, "key_hex": cand_bytes.hex(), "candidato": cand})
    if len(cand) == 64:
        try:
            raw_32 = bytes.fromhex(cand)
            secp_evals += 1
            is_hit, who = check_secp256k1_privkey(raw_32)
            if is_hit:
                secp_hits.append({"target": who, "key_hex": raw_32.hex(), "candidato": cand})
        except Exception:
            pass

elapsed = time.time() - t0

print("\n" + "=" * 85)
print("4. RESULTADOS DE LA EVALUACIÓN CRIPTOGRÁFICA")
print("=" * 85)
print(f"Total candidatos evaluados: {n_candidatos}")
print(f"Total operaciones OpenSSL: {total_ops}")
print(f"Total evaluaciones SECP256K1: {secp_evals}")
print(f"Colisiones de padding PKCS#7: {len(pkcs7_hits)} (Esperado aleatorio: ~{total_ops / 256:.2f})")
print(f"Hits en curva elíptica SECP256K1: {len(secp_hits)}")
print(f"Tiempo transcurrido: {elapsed:.2f} s ({total_ops / elapsed:.1f} ops/s)")

results_data = {
    "paso": "6.59",
    "demostracion": 190,
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    "n_candidatos": n_candidatos,
    "total_ops": total_ops,
    "secp_evals": secp_evals,
    "pkcs7_hits_count": len(pkcs7_hits),
    "secp_hits_count": len(secp_hits),
    "elapsed_seconds": elapsed,
    "pkcs7_sample": pkcs7_hits[:15],
    "secp_hits": secp_hits
}

out_path = BASE_DIR / "paso_6_59_results.json"
out_path.write_text(json.dumps(results_data, indent=2))
print(f"Resultados exportados a: {out_path}")
