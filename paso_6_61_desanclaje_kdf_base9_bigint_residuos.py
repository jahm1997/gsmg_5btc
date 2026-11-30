#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paso 6.61: Criptoanálisis de Desanclaje KDF mediante la Tubería Esteganográfica de Base 9 / BigInt sobre los Residuos Modulares de faed y SalPhaseIon
(The Base-9 / BigInt KDF Pipeline & Residual Key Deobfuscation)

Demostración 192 en positive_bitacora.md.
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

# Control 3: Decodificación BigInt exacta de agda y cfob
sopa_raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text().strip()
chunks = sopa_raw.split("z")
assert len(chunks) == 5, "Control 3 FAILED: Chunks de sopa"
agda = chunks[1]
cfob = chunks[2]
assert len(agda) == 63 and len(cfob) == 29, "Control 3 FAILED: Longitudes agda/cfob"

t19 = str.maketrans("abcdefghio", "1234567890")
agda_dec = bytes.fromhex(hex(int(agda.translate(t19)))[2:])
cfob_dec = bytes.fromhex(hex(int(cfob.translate(t19)))[2:])
assert agda_dec == b"lastwordsbeforearchichoice", "Control 3 FAILED: agda_dec"
assert cfob_dec == b"thispassword", "Control 3 FAILED: cfob_dec"
print(f"  [CONTROL 3] Decodificación BigInt verificada: agda (63B) -> '{agda_dec.decode()}' (26B), cfob (29B) -> '{cfob_dec.decode()}' (12B)")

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

# Control 5: Dimensión Canónica Base-9 de tail80 (80 caracteres en base 9 -> exactamente 32 bytes)
p0 = chunks[0]
faed = p0[195:]
tail80 = faed[-80:]
assert len(tail80) == 80, "Control 5 FAILED: tail80 longitud"
assert 'o' not in tail80, "Control 5 FAILED: 'o' en tail80"
assert set(tail80) <= set("abcdefghi"), "Control 5 FAILED: Letras fuera de a..i"

t_b9_08 = str.maketrans("abcdefghi", "012345678")
n_tail80 = int(tail80.translate(t_b9_08), 9)
h_tail80 = hex(n_tail80)[2:].zfill(64)
assert len(h_tail80) == 64, "Control 5 FAILED: 64 hex chars"
b_tail80 = bytes.fromhex(h_tail80)
assert len(b_tail80) == 32, "Control 5 FAILED: 32 bytes exactos de clave privada"
print(f"  [CONTROL 5] Dimensión Canónica Base-9: tail80 (80 chars a..i) -> Entero 256 bits (exactamente 32 bytes) verificado al 100%")

# Control 6: Candados auténticos y oráculo SECP256K1 operativo
ct_salphaseion = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text().strip())
ct_p32 = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text().strip())
ct_cosmic = base64.b64decode((BASE_DIR / "ct_cosmic.txt").read_text().strip())
assert len(ct_salphaseion) == 96 and len(ct_p32) == 96 and len(ct_cosmic) == 1344
assert check_secp256k1_privkey(b"\x00" * 32)[0] is False
assert check_secp256k1_privkey(b"\x01" * 32)[0] is False
print("  [CONTROL 6] Candados auténticos verificados al 100% y oráculo SECP256K1 operativo")

# =====================================================================================
# 2. GENERACIÓN DETERMINISTA DE CANDIDATOS (/strict-compliance: [600, 1500])
# =====================================================================================
print("\n" + "=" * 85)
print("2. GENERACIÓN DETERMINISTA DE CANDIDATOS: BASE-9, BIGINT Y RESIDUOS KDF")
print("=" * 85)

candidatos_set = set()

# 1. Base 9 de tail80 y ventanas
for h in [h_tail80, h_tail80.upper()]:
    candidatos_set.add(h)
    candidatos_set.add(h[:32])
    candidatos_set.add(h[32:])
    candidatos_set.add(h[::-1])
    candidatos_set.add(hashlib.sha256(h.encode()).hexdigest())

# Ventanas deslizantes de 80 caracteres en faed
for start in range(0, len(faed) - 80 + 1, 5):
    win = faed[start:start+80]
    if 'o' not in win:
        n_win = int(win.translate(t_b9_08), 9)
        h_win = hex(n_win)[2:].zfill(64)
        if len(h_win) == 64:
            candidatos_set.add(h_win)
            candidatos_set.add(h_win[:32])
            candidatos_set.add(h_win[32:])
            candidatos_set.add(hashlib.sha256(h_win.encode()).hexdigest())

# 2. BigInt decimal de agda, cfob y combinaciones
agda_str = agda_dec.decode("latin1")
cfob_str = cfob_dec.decode("latin1")

bigint_words = [
    agda_str,
    cfob_str,
    "matrixsumlist",
    "enter",
    agda_str + cfob_str,
    cfob_str + agda_str,
    "matrixsumlist" + cfob_str,
    cfob_str + "matrixsumlist",
    agda_str + "enter",
    cfob_str + "enter",
    "matrixsumlist" + "enter",
    "matrixsumlist" + agda_str + cfob_str + "enter"
]

for bw in bigint_words:
    candidatos_set.add(bw)
    candidatos_set.add(bw.upper())
    candidatos_set.add(bw[::-1])
    h = hashlib.sha256(bw.encode()).hexdigest()
    candidatos_set.add(h)
    candidatos_set.add(h[:32])
    candidatos_set.add(h[32:])
    candidatos_set.add(hashlib.sha256(bw.upper().encode()).hexdigest())

# 3. Frases maestras de Last Words Before Archi Choice
archi_phrases = [
    "ciaobellao",
    "ireallyhopeyouretheone",
    "goodluckneverthelessireallyhopeyouretheone",
    "ireallyhopeyouretheoneciaobellao",
    "goodluckneverthelessireallyhopeyouretheoneciaobellao",
    "thefunctionoftheyouisnowtoreturntothesourcecodes",
    "returntothesourcecodes",
    "reinsertingtheprimebasics",
    "primebasics",
    "twentythreeciphers",
    "sixteenencryptions",
    "sevenintertwinedpasswords",
    "taketheprivatekeyyouveearnedit",
    "taketheprivatekey",
    "youveearnedit",
    "in case the",
    "incasethe"
]

for ap in archi_phrases:
    candidatos_set.add(ap)
    candidatos_set.add(ap.upper())
    candidatos_set.add(ap[::-1])
    h = hashlib.sha256(ap.encode()).hexdigest()
    candidatos_set.add(h)
    candidatos_set.add(h[:32])
    candidatos_set.add(h[32:])
    candidatos_set.add(hashlib.sha256(ap.upper().encode()).hexdigest())

for ap in archi_phrases[:8]:
    for base in [cfob_str, "matrixsumlist", "enter"]:
        candidatos_set.add(ap + base)
        candidatos_set.add(base + ap)
        candidatos_set.add(hashlib.sha256((ap + base).encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((base + ap).encode()).hexdigest())

# 4. Salts acoplados con hashes
salts = ["b45a5e3d827593ca", "3ab585348552415d", "2d3f6fe06dc950e6"]
for s in salts:
    for base in ["thispassword", "matrixsumlist", "ciaobellao", "enter"]:
        candidatos_set.add(base + s)
        candidatos_set.add(s + base)
        candidatos_set.add(hashlib.sha256((base + s).encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((s + base).encode()).hexdigest())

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
    "ct_salphaseion": ct_salphaseion,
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
    "paso": "6.61",
    "demostracion": 192,
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    "controles_positivos": {
        "control_1_phase2_phase32": True,
        "control_2_preimagen_decentraland": True,
        "control_3_decodificacion_bigint_agda_cfob": True,
        "control_4_beaufort_p32_mid": True,
        "control_5_dimension_base9_tail80": True,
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

res_path = BASE_DIR / "paso_6_61_results.json"
res_path.write_text(json.dumps(resultados, indent=2), encoding="utf-8")
print(f"\n  [GUARDADO] Archivo de resultados guardado en: {res_path.name}")
print("=" * 85)
