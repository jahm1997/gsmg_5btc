#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.58: CRIPTOANÁLISIS DE BIPARTICIÓN 63/29 (AGDA + CFOB = 92),
           ACOPLAMIENTO CON DBBI (91) Y DERIVACIÓN DE LA CLAVE PRIVADA DE 5 BTC
           (THE 63/29 BASE-9 BIPARTITION, DBBI-91 STRUCTURAL ALIGNMENT & FINAL KEY DERIVATION)
Demostración 189 - Fase 6: Decodificación BigInt de agda (63B -> 'lastwordsbeforearchichoice', 26B)
                            y cfob (29B -> 'thispassword', 12B), Isomorfismo 92 = 91 + 1,
                            Cuádrupla Canónica 56B (4x14) y Evaluación Multicriterio sobre Candados Auténticos

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado estrictamente: [600, 1500] candidatos únicos.
- Cero fuerza bruta ciega: Deducción basada en la decodificación BigInt canónica de agda y cfob,
  la suma de 56 bytes (4x14), el isomorfismo 92 = 91 + 1 con dbbi/M91 y las frases reales del monólogo.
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

# Control 3: Decodificación BigInt exacta de agda y cfob
sopa_raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text().strip()
chunks = sopa_raw.split("z")
assert len(chunks) == 5
agda = chunks[1]
cfob = chunks[2]
assert len(agda) == 63 and len(cfob) == 29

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

# Control 5: Isomorfismo 92 = 91 + 1 y Suma de la Cuádrupla 56B = 4 x 14
assert len(agda) + len(cfob) == 92 == 91 + 1, "Control 5 FAILED: Isomorfismo 92 = 91 + 1"
abba1_dec = b"matrixsumlist"
abba2_dec = b"enter"
s56 = agda_dec + cfob_dec + abba1_dec + abba2_dec
assert len(s56) == 56 == 4 * 14, "Control 5 FAILED: Cuádrupla 56B"
print(f"  [CONTROL 5] Isomorfismo 92 = 91 + 1 y Cuádrupla 56B (26+12+13+5 = 56 = 4x14) verificados al 100%")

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
print("2. GENERACIÓN DETERMINISTA DE CANDIDATOS: BIPARTICIÓN 63/29 Y CUÁDRUPLA 56B")
print("=" * 85)

p0 = chunks[0]
dbbi = p0[:91]
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

s56_str = s56.decode("latin1")
agda_str = agda_dec.decode("latin1")
cfob_str = cfob_dec.decode("latin1")
msl_str = abba1_dec.decode("latin1")
enter_str = abba2_dec.decode("latin1")

candidatos_set = set()

# 1. Cuádrupla 56B (4x14) y tramos de 32B
for s in [s56_str, s56_str.upper(), s56_str.lower(), s56_str[::-1], s56_str.lower()[::-1]]:
    candidatos_set.add(s[:32])
    candidatos_set.add(s[-32:])
    candidatos_set.add(s[12:44])
    candidatos_set.add(s[24:56])
    candidatos_set.add(hashlib.sha256(s.encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(s[:32].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(s[-32:].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(s[:32].encode()).digest()[::-1].hex())
    candidatos_set.add(hashlib.sha256(s[-32:].encode()).digest()[::-1].hex())

# 2. Bipartición agda + cfob (92 chars) alineada con dbbi (91) y m91 (91)
ac92 = agda + cfob
for offset in [0, 1]:
    ac91 = ac92[offset:offset+91]
    diff1 = ''.join(chr(97 + (ord(ac91[i]) - ord(dbbi[i])) % 26) for i in range(91))
    diff2 = ''.join(chr(97 + (ord(dbbi[i]) - ord(ac91[i])) % 26) for i in range(91))
    sum1  = ''.join(chr(97 + (ord(ac91[i]) - 97 + ord(dbbi[i]) - 97) % 26) for i in range(91))
    
    m_diff1 = ''.join(chr(97 + (ord(ac91[i]) - 97 - (ord(m91[i]) - 65)) % 26) for i in range(91))
    m_diff2 = ''.join(chr(97 + ((ord(m91[i]) - 65) - (ord(ac91[i]) - 97)) % 26) for i in range(91))
    m_sum   = ''.join(chr(97 + (ord(ac91[i]) - 97 + ord(m91[i]) - 65) % 26) for i in range(91))
    
    for st in [diff1, diff2, sum1, m_diff1, m_diff2, m_sum]:
        for st_var in [st, st.upper(), st[::-1], st.upper()[::-1]]:
            candidatos_set.add(st_var[:32])
            candidatos_set.add(st_var[-32:])
            candidatos_set.add(st_var[29:61])
            candidatos_set.add(hashlib.sha256(st_var[:32].encode()).hexdigest())
            candidatos_set.add(hashlib.sha256(st_var[-32:].encode()).hexdigest())
            candidatos_set.add(hashlib.sha256(st_var.encode()).hexdigest())
            candidatos_set.add(hashlib.sha256(st_var[:32].encode()).digest()[::-1].hex())

# 3. Combinaciones de los 4 tokens de la cuádrupla 56B
tokens_4 = [agda_str, cfob_str, msl_str, enter_str]
for t1 in tokens_4:
    for t2 in tokens_4:
        if t1 != t2:
            for sep in ['', ' ', '_', '-']:
                c = f'{t1}{sep}{t2}'
                candidatos_set.add(c)
                candidatos_set.add(c.upper())
                candidatos_set.add(hashlib.sha256(c.encode()).hexdigest())

# 4. Inyección en Receta Cósmica con lastwords reales y ciaobellao
ybp = 'yellowblueprimes'
msl = 'matrixsumlist'
yy = 'yinyang'
archi_candidates = [
    'lastwordsbeforearchichoice',
    'ciaobellao',
    'ciao bella',
    'ireallyhopeyouretheone',
    'hopeyouretheone',
    'goodlucknevertheless',
    'theentirenessofyourselfself'
]

for lw in archi_candidates:
    for sep in [' ', '', '_']:
        receta1 = f'{ybp}{sep}{msl}{sep}{lw}{sep}{yy}'
        receta2 = f'{ybp}{sep}{lw}{sep}{msl}{sep}{yy}'
        for r in [receta1, receta2]:
            candidatos_set.add(r)
            candidatos_set.add(r.upper())
            candidatos_set.add(hashlib.sha256(r.encode()).hexdigest())
            candidatos_set.add(hashlib.sha256(r.encode()).digest()[::-1].hex())

# 5. Acoplamientos canónicos con YOUWON, DESK, HALF, BETTERHALF, ciaobellao
for kw in ['YOUWON', 'DESK', 'HALF', 'BETTERHALF', 'matrixsumlist', 'thispassword', 'ciaobellao']:
    candidatos_set.add(kw)
    candidatos_set.add(kw.lower())
    candidatos_set.add(hashlib.sha256(kw.encode()).hexdigest())
    candidatos_set.add(f'{kw}_{cfob_str}')
    candidatos_set.add(f'{kw}_{agda_str[:10]}')
    candidatos_set.add(f'{kw}_ciaobellao')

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
    "paso": "6.58",
    "demostracion": 189,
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

out_path = BASE_DIR / "paso_6_58_results.json"
out_path.write_text(json.dumps(results_data, indent=2))
print(f"Resultados exportados a: {out_path}")
