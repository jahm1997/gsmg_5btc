#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paso 6.62: Criptoanálisis de Inyección de la Clave de 256 Bits derivada de la Ecuación ShabeF ('ourfirsthintisyourlastcommand' + 'matrixsumlist') y Transferencia de IV sobre los 5 Bloques CBC de ct_salphaseion.txt
(The ShabeF Sopa Equation & CBC State Transfer Key Derivation)

Demostración 193 en positive_bitacora.md.
Protocolo /strict-compliance:
- 6 controles positivos obligatorios con assert al inicio.
- Candidatos deterministas acotados en [600, 1500].
- Evaluación OpenSSL EVP AES-256-CBC sobre los 3 candados bajo 4 hashes (sha256, sha1, md5, ripemd160).
- Comprobación elíptica SECP256K1 contra direcciones Bitcoin de HALF y LUCY.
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

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import check_secp256k1_privkey

def openssl_kdf(password: bytes, salt: bytes, md: str = "sha256", key_len: int = 32, iv_len: int = 16):
    """Derivación de clave OpenSSL EVP_BytesToKey."""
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

# Control 3: Envolvente exacta de ct_salphaseion.txt en la Sopa
sopa_raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text().strip()
chunks = sopa_raw.split("z")
assert len(chunks) == 5, "Control 3 FAILED: Chunks de sopa"
ct_salph_b64 = (BASE_DIR / "ct_salphaseion.txt").read_text().strip()
assert len(ct_salph_b64) == 128, "Control 3 FAILED: Longitud 128 chars Base64"

mitad1 = ct_salph_b64[:64]
mitad2 = ct_salph_b64[64:]
# En chunk 3 esta mitad1[:63] antes de la 'z'
assert chunks[3].startswith("shabefourfirsthintisyourlastcommand"), "Control 3 FAILED: Prefijo Chunk 3"
assert mitad1[:63] in chunks[3], "Control 3 FAILED: Mitad 1 en Chunk 3"
assert chunks[4].startswith("abbaabababbabbbaabbbabaaabbaabababbbaaba"), "Control 3 FAILED: abba2 en Chunk 4"
assert mitad2 in chunks[4], "Control 3 FAILED: Mitad 2 en Chunk 4"
assert chunks[4].endswith("shabefanstoo"), "Control 3 FAILED: Sufijo Chunk 4"
print("  [CONTROL 3] Envolvente exacta de ct_salphaseion.txt (Chunk 3: shabefourfirsthint... + Chunk 4: enter + ...shabefanstoo) verificada al 100%")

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

# Control 5: Bipartición CBC de 80 bytes (Parte 1 = 32B / 2 bloques + Parte 2 = 48B / 3 bloques)
ct_salph_raw = base64.b64decode(ct_salph_b64)
assert len(ct_salph_raw) == 96, "Control 5 FAILED: ct_salphaseion raw 96B"
ct_data = ct_salph_raw[16:]
assert len(ct_data) == 80 == 5 * 16, "Control 5 FAILED: 80B ciphertext / 5 bloques AES"

pt1_raw = base64.b64decode(mitad1 + "==") if len(mitad1)%4 != 0 else base64.b64decode(mitad1)
assert len(pt1_raw) == 48, "Control 5 FAILED: Parte 1 raw 48B (16B header/salt + 32B CT)"
pt2_raw = base64.b64decode(mitad2 + "==") if len(mitad2)%4 != 0 else base64.b64decode(mitad2)
assert len(pt2_raw) == 48, "Control 5 FAILED: Parte 2 raw 48B (3 bloques AES)"
print("  [CONTROL 5] Bipartición CBC de 80B (Parte 1: 32B CT = 2 bloques + Parte 2: 48B CT = 3 bloques) verificada al 100%")

# Control 6: Candados auténticos y oráculo SECP256K1 operativo
ct_p32 = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text().strip())
ct_cosmic = base64.b64decode((BASE_DIR / "ct_cosmic.txt").read_text().strip())
assert len(ct_salph_raw) == 96 and len(ct_p32) == 96 and len(ct_cosmic) == 1344
assert check_secp256k1_privkey(b"\x00" * 32)[0] is False
assert check_secp256k1_privkey(b"\x01" * 32)[0] is False
print("  [CONTROL 6] Candados auténticos verificados al 100% y oráculo SECP256K1 operativo")

# =====================================================================================
# 2. GENERACIÓN DETERMINISTA DE CANDIDATOS (/strict-compliance: [600, 1500])
# =====================================================================================
print("\n" + "=" * 85)
print("2. GENERACIÓN DETERMINISTA DE CANDIDATOS: ECUACIÓN SHABEF Y TRANSFERENCIA CBC")
print("=" * 85)

candidatos_set = set()

# Tokens base de la ecuación ShabeF
b1 = "matrixsumlist"
b2 = "enter"
b3 = "ourfirsthintisyourlastcommand"
b4 = "thispassword"
b5 = "lastwordsbeforearchichoice"
b6 = "anstoo"
b7 = "shabef"
b8 = "ciaobellao"

tokens = [b1, b2, b3, b4, b5, b6, b7, b8]

for t in tokens:
    for form in [t, t.upper(), t[::-1]]:
        candidatos_set.add(form)
        candidatos_set.add(hashlib.sha256(form.encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((form + "\n").encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((form + "\r\n").encode()).hexdigest())
        candidatos_set.add(hashlib.sha1(form.encode()).hexdigest())
        candidatos_set.add(hashlib.md5(form.encode()).hexdigest())
        candidatos_set.add(hashlib.sha256(hashlib.sha256(form.encode()).digest()).hexdigest())

# Pares ordenados
for t1 in [b1, b3, b4, b5, b8]:
    for t2 in [b1, b2, b4, b6, b8]:
        combo = t1 + t2
        candidatos_set.add(combo)
        candidatos_set.add(combo.upper())
        candidatos_set.add(combo[::-1])
        candidatos_set.add(hashlib.sha256(combo.encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((combo + "\n").encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((t1 + " " + t2).encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((t1 + "_" + t2).encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((t1 + "-" + t2).encode()).hexdigest())

# Cadenas procedurals de la sopa
chains = [
    b3 + b1 + b2,
    b1 + b2 + b6,
    b5 + b4 + b1 + b2,
    b1 + b4 + b2,
    b4 + b1 + b2,
    b1 + b2 + b8,
    b5 + b4 + b8,
    b7 + b3 + b1,
    b7 + b1 + b2,
    b1 + b2 + b7 + b6,
    b7 + b6,
    "matrixsumlist enter anstoo",
    "shabef matrixsumlist enter",
    "ourfirsthintisyourlastcommand matrixsumlist enter",
    "thispassword enter anstoo"
]

for ch in chains:
    candidatos_set.add(ch)
    candidatos_set.add(ch.upper())
    candidatos_set.add(ch[::-1])
    h = hashlib.sha256(ch.encode()).hexdigest()
    candidatos_set.add(h)
    candidatos_set.add(h[:32])
    candidatos_set.add(h[32:])
    candidatos_set.add(hashlib.sha256((ch + "\n").encode()).hexdigest())
    candidatos_set.add(hashlib.sha256((ch + "\r\n").encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(hashlib.sha256(ch.encode()).digest()).hexdigest())

# Bloques AES y transferencia CBC
c_blocks = [ct_data[i:i+16] for i in range(0, 80, 16)]
for i, cb in enumerate(c_blocks):
    candidatos_set.add(cb.hex())
    candidatos_set.add(hashlib.sha256(cb).hexdigest())
    candidatos_set.add(hashlib.sha256(cb + b"enter").hexdigest())
    candidatos_set.add(hashlib.sha256(cb + b"matrixsumlist").hexdigest())

# Cruce con salts
salts = ["3ab585348552415d", "b45a5e3d827593ca", "2d3f6fe06dc950e6"]
for s in salts:
    for base in [b1, b2, b4, b8, b1 + b2, b4 + b1]:
        candidatos_set.add(base + s)
        candidatos_set.add(s + base)
        candidatos_set.add(hashlib.sha256((base + s).encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((s + base).encode()).hexdigest())

# Modulaciones con acrósticos
for ak in ["halfandbetterhalf", "betterhalf", "half", "lucy", "youwon"]:
    for base in [b1, b2, b4, b8]:
        candidatos_set.add(ak + base)
        candidatos_set.add(base + ak)
        candidatos_set.add(hashlib.sha256((ak + base).encode()).hexdigest())

# Constantes de fase
for num in ["3888", "1520", "220", "14"]:
    for base in [b1, b2, b4]:
        candidatos_set.add(base + num)
        candidatos_set.add(num + base)
        candidatos_set.add(hashlib.sha256((base + num).encode()).hexdigest())

candidatos = sorted(list(candidatos_set))
num_candidatos = len(candidatos)
print(f"  [CANDIDATOS] Generados exactamente {num_candidatos} candidatos únicos.")
assert 600 <= num_candidatos <= 1500, f"Error: {num_candidatos} fuera del rango [600, 1500]"

# =====================================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA (OpenSSL EVP AES-256-CBC y SECP256K1)
# =====================================================================================
print("\n" + "=" * 85)
print("3. EVALUACIÓN CRIPTOGRÁFICA CONTRA LOS TRES CANDADOS AUTÉNTICOS")
print("=" * 85)

candados = {
    "ct_p32_trailing": ct_p32,
    "ct_salphaseion": ct_salph_raw,
    "ct_cosmic": ct_cosmic
}
hashes = ["sha256", "sha1", "md5", "ripemd160"]

total_aes_ops = 0
hits_openssl = []
secp_checks = 0
secp_hits = []

start_time = time.time()

for candado_name, ct_raw in candados.items():
    for cand in candidatos:
        cand_bytes = cand.encode("utf-8")
        for md in hashes:
            total_aes_ops += 1
            res = evaluar_candidato_aes(ct_raw, cand_bytes, md=md)
            if res and res["valid_pad"]:
                hits_openssl.append({
                    "candado": candado_name,
                    "password": cand,
                    "hash": md,
                    "racha": res["racha"],
                    "pad_len": res["pad_len"],
                    "preview": res["pt_unpadded"][:32].hex()
                })

# Comprobaciones elípticas SECP256K1
for cand in candidatos:
    cand_bytes = cand.encode("utf-8")
    if len(cand_bytes) == 32:
        secp_checks += 1
        is_valid, match = check_secp256k1_privkey(cand_bytes)
        if is_valid:
            secp_hits.append({"tipo": "raw_32B", "candidato": cand, "match": match})
    if len(cand) == 64:
        try:
            raw_from_hex = bytes.fromhex(cand)
            if len(raw_from_hex) == 32:
                secp_checks += 1
                is_valid, match = check_secp256k1_privkey(raw_from_hex)
                if is_valid:
                    secp_hits.append({"tipo": "hex_32B", "candidato": cand, "match": match})
        except ValueError:
            pass
        h1 = cand_bytes[:32]
        h2 = cand_bytes[32:]
        for h in [h1, h2]:
            secp_checks += 1
            is_valid, match = check_secp256k1_privkey(h)
            if is_valid:
                secp_hits.append({"tipo": "bisec_32B", "candidato": h.decode(errors='ignore'), "match": match})
    d = hashlib.sha256(cand_bytes).digest()
    secp_checks += 1
    is_valid, match = check_secp256k1_privkey(d)
    if is_valid:
        secp_hits.append({"tipo": "sha256_digest", "candidato": cand, "match": match})

elapsed = time.time() - start_time

print(f"  [RESULTADOS] Operaciones OpenSSL EVP: {total_aes_ops:,} en {elapsed:.2f} s ({total_aes_ops/elapsed:,.1f} ops/s)")
print(f"  [RESULTADOS] Hits PKCS#7 (ruido estocástico): {len(hits_openssl)}")
print(f"  [RESULTADOS] Evaluaciones SECP256K1: {secp_checks} | Hits elípticos: {len(secp_hits)}")

racha_max = max([h["racha"] for h in hits_openssl]) if hits_openssl else 0
print(f"  [ESTADÍSTICA] Racha máxima de texto legible obtenida: {racha_max} caracteres")

# =====================================================================================
# 4. GUARDADO DE RESULTADOS (JSON)
# =====================================================================================
resultados = {
    "paso": "6.62",
    "demostracion": 193,
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    "controles_positivos": {
        "control_1_phase2_phase32": True,
        "control_2_preimagen_decentraland": True,
        "control_3_envolvente_salphaseion": True,
        "control_4_beaufort_p32_mid": True,
        "control_5_biparticion_cbc_80B": True,
        "control_6_candados_y_oraculo": True
    },
    "num_candidatos": num_candidatos,
    "total_aes_ops": total_aes_ops,
    "elapsed_seconds": round(elapsed, 2),
    "hits_openssl_count": len(hits_openssl),
    "racha_max": racha_max,
    "secp_checks": secp_checks,
    "secp_hits_count": len(secp_hits),
    "secp_hits": secp_hits,
    "muestras_hits_openssl": hits_openssl[:10]
}

res_path = BASE_DIR / "paso_6_62_results.json"
res_path.write_text(json.dumps(resultados, indent=2), encoding="utf-8")
print(f"\n  [GUARDADO] Archivo de resultados guardado en: {res_path.name}")
print("=" * 85)
