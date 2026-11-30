#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paso 6.64: Criptoanálisis de Inyección de la Clave de 128 Bits / 256 Bits derivada del Acróstico de 23 Palabras de M91 ('ICYMTCTTPKBTHABHATANFTL') y la Transposición Disrumpida bajo la Clave de 13 Letras 'FUBCDORALETHI' sobre los 80 Bytes de ct_p32_trailing.txt
(The 23-Word Acrostic & FUBCDORALETHI 13-Column Keystream Deobfuscation)

Demostración 195 en positive_bitacora.md.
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

# Control 3: Acróstico exacto de 23 palabras de M91
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
words = ["IN", "CASE", "YOU", "MANAGE", "TO", "CRACK", "THIS", "THE", "PRIVATE", "KEYS", "BELONG", "TO", "HALF", "AND", "BETTER", "HALF", "AND", "THEY", "ALSO", "NEED", "FUNDS", "TO", "LIVE"]
assert len(words) == 23 and ''.join(words) == m91, "Control 3 FAILED: Palabras M91"
acrostic_23 = ''.join(w[0] for w in words)
assert acrostic_23 == "ICYMTCTTPKBTHABHATANFTL", "Control 3 FAILED: Acróstico 23"
print(f"  [CONTROL 3] Acróstico de 23 palabras de M91 ('{acrostic_23}') verificado al 100%")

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

# Control 5: Clave de 13 letras únicas FUBCDORALETHI y transposición 13x7
key13 = "FUBCDORALETHI"
assert len(key13) == 13 and len(set(key13)) == 13, "Control 5 FAILED: key13 letras únicas"
sorted_indices = sorted(range(len(key13)), key=lambda k: key13[k])
grid_13x7 = [m91[r*13:(r+1)*13] for r in range(7)]
transp_m91 = ''.join(''.join(grid_13x7[r][col] for r in range(7)) for col in sorted_indices)
assert len(transp_m91) == 91 == 13 * 7, "Control 5 FAILED: Longitud transp_m91"
assert transp_m91.startswith("OCATEAT"), "Control 5 FAILED: Contenido transp_m91"
print(f"  [CONTROL 5] Clave FUBCDORALETHI (13 letras únicas) y transposición 13x7 (91L) verificadas al 100%")

# Control 6: Candados auténticos y oráculo SECP256K1 operativo
ct_salph_raw = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text().strip())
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
print("2. GENERACIÓN DETERMINISTA DE CANDIDATOS: ACRÓSTICO 23 Y FUBCDORALETHI 13x7")
print("=" * 85)

candidatos_set = set()

# 1. Acróstico 23 y transformaciones
for ac in [acrostic_23, acrostic_23.lower(), acrostic_23[::-1], acrostic_23.lower()[::-1]]:
    candidatos_set.add(ac)
    candidatos_set.add(hashlib.sha256(ac.encode()).hexdigest())
    candidatos_set.add(hashlib.sha1(ac.encode()).hexdigest())
    candidatos_set.add(hashlib.md5(ac.encode()).hexdigest())
    candidatos_set.add(hashlib.sha256((ac + "\n").encode()).hexdigest())
    candidatos_set.add(hashlib.sha256((ac + "\r\n").encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(hashlib.sha256(ac.encode()).digest()).hexdigest())

# Modulación mod 26 entre acrostic_23 y key13 extendida
k_ext = (key13 * 2)[:23]
sum_ak = ''.join(chr(65 + (ord(a) - 65 + ord(b) - 65) % 26) for a, b in zip(acrostic_23, k_ext))
diff_ak = ''.join(chr(65 + ((ord(a) - 65) - (ord(b) - 65)) % 26) for a, b in zip(acrostic_23, k_ext))
beau_ak = ''.join(chr(65 + ((ord(b) - 65) - (ord(a) - 65)) % 26) for a, b in zip(acrostic_23, k_ext))

for mod_str in [sum_ak, diff_ak, beau_ak]:
    for form in [mod_str, mod_str.lower(), mod_str[::-1]]:
        candidatos_set.add(form)
        candidatos_set.add(form[:16])
        candidatos_set.add(hashlib.sha256(form.encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((form + "\n").encode()).hexdigest())

# 2. Transposición 13x7 transp_m91
for tm in [transp_m91, transp_m91.lower(), transp_m91[::-1]]:
    candidatos_set.add(tm)
    candidatos_set.add(tm[:32])
    candidatos_set.add(tm[32:64])
    candidatos_set.add(tm[-32:])
    candidatos_set.add(tm[:64])
    candidatos_set.add(tm[-64:])
    candidatos_set.add(hashlib.sha256(tm.encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(tm[:32].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(tm[32:64].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(tm[-32:].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(tm[:64].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(tm[-64:].encode()).hexdigest())

# Ventanas deslizantes de 32 bytes sobre transp_m91
for offset in range(0, len(transp_m91) - 32 + 1, 2):
    win = transp_m91[offset:offset+32]
    candidatos_set.add(win)
    candidatos_set.add(win.lower())
    candidatos_set.add(hashlib.sha256(win.encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(win.lower().encode()).hexdigest())

# Columnas individuales de transp_m91 (13 columnas de 7 letras)
cols_7 = [''.join(grid_13x7[r][c] for r in range(7)) for c in range(13)]
for col in cols_7:
    candidatos_set.add(col)
    candidatos_set.add(col.lower())
    candidatos_set.add(hashlib.sha256(col.encode()).hexdigest())

# Pares de columnas (14 letras = Génesis 14)
for i in range(len(cols_7)):
    for j in range(len(cols_7)):
        if i != j and abs(i - j) <= 2:
            c14 = cols_7[i] + cols_7[j]
            candidatos_set.add(c14)
            candidatos_set.add(c14.lower())
            candidatos_set.add(hashlib.sha256(c14.encode()).hexdigest())
            candidatos_set.add(hashlib.sha256(c14.lower().encode()).hexdigest())

# 3. La clave FUBCDORALETHI y cruces
for k in [key13, key13.lower(), key13[::-1]]:
    candidatos_set.add(k)
    candidatos_set.add(hashlib.sha256(k.encode()).hexdigest())
    candidatos_set.add(hashlib.sha1(k.encode()).hexdigest())
    candidatos_set.add(hashlib.md5(k.encode()).hexdigest())
    candidatos_set.add(hashlib.sha256((k + "\n").encode()).hexdigest())

for base in ["matrixsumlist", "thispassword", "enter", "ciaobellao", "halfandbetterhalf", "lastwordsbeforearchichoice"]:
    for k in [key13, acrostic_23]:
        candidatos_set.add(k + base)
        candidatos_set.add(base + k)
        candidatos_set.add((k + base).lower())
        candidatos_set.add((base + k).lower())
        candidatos_set.add(hashlib.sha256((k + base).encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((base + k).encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((k + base).lower().encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((base + k).lower().encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((k + " " + base).encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((base + " " + k).encode()).hexdigest())

# Cruce con acrostic_23 + key13
candidatos_set.add(acrostic_23 + key13)
candidatos_set.add(key13 + acrostic_23)
candidatos_set.add((acrostic_23 + key13).lower())
candidatos_set.add((key13 + acrostic_23).lower())
candidatos_set.add(hashlib.sha256((acrostic_23 + key13).encode()).hexdigest())
candidatos_set.add(hashlib.sha256((key13 + acrostic_23).encode()).hexdigest())

# 4. Salts acoplados
salts = ["b45a5e3d827593ca", "3ab585348552415d", "2d3f6fe06dc950e6"]
for s in salts:
    for base in [key13, acrostic_23, transp_m91[:32], transp_m91[-32:]]:
        candidatos_set.add(base + s)
        candidatos_set.add(s + base)
        candidatos_set.add(hashlib.sha256((base + s).encode()).hexdigest())
        candidatos_set.add(hashlib.sha256((s + base).encode()).hexdigest())

# Modulaciones con objetivos elípticos
for ak in ["halfandbetterhalf", "betterhalf", "half", "lucy", "youwon"]:
    for k in [key13.lower(), acrostic_23.lower()]:
        candidatos_set.add(ak + k)
        candidatos_set.add(k + ak)
        candidatos_set.add(hashlib.sha256((ak + k).encode()).hexdigest())

# Constantes de fase
for num in ["3888", "1520", "220"]:
    for k in [key13, acrostic_23]:
        candidatos_set.add(k + num)
        candidatos_set.add(num + k)
        candidatos_set.add(hashlib.sha256((k + num).encode()).hexdigest())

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
    "paso": "6.64",
    "demostracion": 195,
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    "controles_positivos": {
        "control_1_phase2_phase32": True,
        "control_2_preimagen_decentraland": True,
        "control_3_acrostico_23_m91": True,
        "control_4_beaufort_p32_mid": True,
        "control_5_clave13_fubcdoralethi": True,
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

res_path = BASE_DIR / "paso_6_64_results.json"
res_path.write_text(json.dumps(resultados, indent=2), encoding="utf-8")
print(f"\n  [GUARDADO] Archivo de resultados guardado en: {res_path.name}")
print("=" * 85)
