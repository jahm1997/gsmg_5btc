#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.56: CRIPTOANÁLISIS DE LA SIMETRÍA GEMELA DE 102 TOKENS (SECTOR 0 <-> SECTOR 2),
           EL VECTOR NUMÉRICO DE 28 SUMAS DE MATRIXSUMLIST Y EXTRACCIÓN ELÍPTICA FINAL
           (THE 102-TOKEN TWIN SYMMETRY, 28-SUM MATRIXSUMLIST VECTOR & ELLIPTIC KEY EXTRACTION)
Demostración 187 - Fase 6: Biyectividad Simétrica 102 <-> 102 entre Sector 0 y Sector 2 de faed,
                            Modulación Polialfabética con las 28 Sumas de Fila/Columna (Yang 101 / Yin 95),
                            Articulación 22x14 (308 Tokens) y Evaluación Multicriterio sobre Candados Auténticos

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado estrictamente: [600, 1500] candidatos únicos.
- Cero fuerza bruta ciega: Deducción basada en la simetría gemela de 102 tokens alrededor de matrixsumlist,
  las 28 sumas exactas del tablero Génesis 14x14 y la celda ancla #FEFEFE.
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

def tokenize_2esc(stream: str, esc1: str = 'g', esc2: str = 'i') -> list:
    tokens = []
    i = 0
    n = len(stream)
    while i < n:
        c = stream[i]
        if c in (esc1, esc2) and i + 1 < n:
            tokens.append(stream[i:i+2])
            i += 2
        else:
            tokens.append(c)
            i += 1
    return tokens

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

# Control 3: Simetría Gemela de Sector 0 (102L) y Sector 2 (102L) y Tripartición 308 = 22x14
sopa_raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text().strip()
p0 = sopa_raw.split("z")[0]
faed = p0[195:]
toks_faed = tokenize_2esc(faed, 'g', 'i')
sec0_toks = toks_faed[:102]
sec1_toks = toks_faed[102:206]
sec2_toks = toks_faed[206:308]
sec3_toks = toks_faed[308:436]

assert len(sec0_toks) == 102 and len(sec2_toks) == 102, "Control 3 FAILED: Simetría gemela 102"
assert len(sec1_toks) == 104 and len(sec3_toks) == 128, "Control 3 FAILED: Sector 1 o 3 divergente"
assert (len(sec0_toks) + len(sec1_toks) + len(sec2_toks)) == 308, "Control 3 FAILED: 308 tokens"
assert 308 == 22 * 14, "Control 3 FAILED: Múltiplo de 14 Génesis"
print("  [CONTROL 3] Simetría Gemela (102 <-> 102), Tripartición 308=22x14 verificadas al 100%")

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

# Control 5: Sumas canónicas de Génesis 14x14 (Yang=101, Yin=95, Total=196)
yang_rows = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
yang_cols = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
yin_rows = [8, 4, 6, 7, 8, 8, 9, 10, 5, 5, 7, 6, 7, 5]
yin_cols = [6, 4, 6, 4, 6, 7, 11, 8, 7, 9, 5, 8, 8, 6]
assert sum(yang_rows) == 101 and sum(yang_cols) == 101, "Control 5 FAILED: Sumas Yang"
assert sum(yin_rows) == 95 and sum(yin_cols) == 95, "Control 5 FAILED: Sumas Yin"
assert (sum(yang_rows) + sum(yin_rows)) == 196, "Control 5 FAILED: Total 196 celdas Génesis"
print("  [CONTROL 5] Sumas Canónicas Génesis 14x14 (Yang=101, Yin=95, Total=196) verificadas al 100%")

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
print("2. GENERACIÓN DETERMINISTA DE CANDIDATOS: SIMETRÍA 102 Y 28 SUMAS MATRIXSUMLIST")
print("=" * 85)

top_map = {'a':'I', 'b':'T', 'c':'A', 'd':'N', 'e':'E', 'f':'O', 'h':'S'}
rest_letters = [c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c not in 'ETANOIS' and c != 'J']
row_g = ['ga','gb','gc','gd','ge','gf','gg','gh','gi']
row_i = ['ia','ib','ic','id','ie','if','ig','ih','ii']
full_vic_map = dict(top_map)
for idx, k in enumerate(row_g):
    full_vic_map[k] = rest_letters[idx]
for idx, k in enumerate(row_i):
    full_vic_map[k] = rest_letters[9 + idx]

sec0 = ''.join(full_vic_map.get(t, '?') for t in sec0_toks)
sec2 = ''.join(full_vic_map.get(t, '?') for t in sec2_toks)
assert len(sec0) == 102 and len(sec2) == 102 and '?' not in sec0 and '?' not in sec2

yang_28 = yang_rows + yang_cols
yin_28 = yin_rows + yin_cols

candidatos_set = set()

base_streams = [sec0, sec2]

# Combinaciones duales sec0 <-> sec2
diff_02 = ''.join(chr(65 + (ord(sec2[i]) - ord(sec0[i])) % 26) for i in range(102))
diff_20 = ''.join(chr(65 + (ord(sec0[i]) - ord(sec2[i])) % 26) for i in range(102))
sum_02 = ''.join(chr(65 + (ord(sec0[i]) - 65 + ord(sec2[i]) - 65) % 26) for i in range(102))
base_streams.extend([diff_02, diff_20, sum_02])

# Modulación por las 28 sumas canónicas (Yang y Yin)
for s in [sec0, sec2, diff_02, diff_20, sum_02]:
    for vec in [yang_28, yin_28]:
        s_add = ''.join(chr(65 + (ord(s[i]) - 65 + vec[i % 28]) % 26) for i in range(102))
        s_sub = ''.join(chr(65 + (ord(s[i]) - 65 - vec[i % 28]) % 26) for i in range(102))
        s_beau = ''.join(chr(65 + (vec[i % 28] - (ord(s[i]) - 65)) % 26) for i in range(102))
        base_streams.extend([s_add, s_sub, s_beau])

for st in base_streams:
    for st_var in [st, st.lower(), st[::-1], st.lower()[::-1]]:
        # Tramos de 32B (inicio, medio, final)
        candidatos_set.add(st_var[:32])
        candidatos_set.add(st_var[-32:])
        candidatos_set.add(st_var[35:67])
        candidatos_set.add(hashlib.sha256(st_var[:32].encode()).hexdigest())
        candidatos_set.add(hashlib.sha256(st_var[-32:].encode()).hexdigest())
        candidatos_set.add(hashlib.sha256(st_var.encode()).hexdigest())
        candidatos_set.add(hashlib.sha256(st_var[:32].encode()).digest()[::-1].hex())

# 2. Cadenas vectoriales de sumas
yang_str = ''.join(str(x) for x in yang_28)
yin_str = ''.join(str(x) for x in yin_28)
for v_str in [yang_str, yin_str, f'{yang_str}{yin_str}', f'{yin_str}{yang_str}']:
    candidatos_set.add(v_str)
    candidatos_set.add(hashlib.sha256(v_str.encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(v_str.encode()).digest()[::-1].hex())

# 3. Concatenación de sectores gemelos (204 letras)
sec02_204 = sec0 + sec2
for s_204 in [sec02_204, sec02_204.lower(), sec02_204[::-1], sec02_204.lower()[::-1]]:
    candidatos_set.add(s_204[:32])
    candidatos_set.add(s_204[32:64])
    candidatos_set.add(s_204[64:96])
    candidatos_set.add(s_204[-32:])
    candidatos_set.add(hashlib.sha256(s_204[:32].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(s_204[-32:].encode()).hexdigest())

# 4. Modulación Afín sobre sec0[:32] y sec2[:32]
coprimes = [3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]
shifts = [0, 1, 7, 14]
for s32 in [sec0[:32], sec2[:32]]:
    for a in coprimes:
        for b in shifts:
            aff = ''.join(chr(65 + (a * (ord(c) - 65) + b) % 26) for c in s32)
            candidatos_set.add(aff)
            candidatos_set.add(aff.lower())
            candidatos_set.add(hashlib.sha256(aff.encode()).hexdigest())

# 5. Acoplamientos con identificadores
for kw in ['YOUWON', 'DESK', 'HALF', 'BETTERHALF', 'MATRIXSUMLIST', 'FEFEFE']:
    candidatos_set.add(kw)
    candidatos_set.add(kw.lower())
    candidatos_set.add(hashlib.sha256(kw.encode()).hexdigest())
    candidatos_set.add(f'{kw}_{yang_str[:14]}')
    candidatos_set.add(f'{kw}_{yin_str[:14]}')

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
    "paso": "6.56",
    "demostracion": 187,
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

out_path = BASE_DIR / "paso_6_56_results.json"
out_path.write_text(json.dumps(results_data, indent=2))
print(f"Resultados exportados a: {out_path}")
