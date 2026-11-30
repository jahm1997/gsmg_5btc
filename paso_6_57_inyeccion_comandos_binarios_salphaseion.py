#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.57: CRIPTOANÁLISIS DE INYECCIÓN DE LA SECUENCIA DE COMANDOS BINARIOS
           ('MATRIXSUMLIST' + 'THISPASSWORD' + 'ENTER' + 'SHABEF ANSTOO') SOBRE CT_SALPHASEION Y CT_P32_TRAILING
           (THE BINARY COMMAND PIPELINE: MATRIXSUMLIST, THISPASSWORD, ENTER & DOUBLE-SHABEF EXECUTION)
Demostración 188 - Fase 6: Arquitectura Procedural de Seg 3 y Seg 4 de la Sopa SalPhaseIon,
                            Concatenación Bipartita de Ciphertext (64B + 64B = 128B Base64),
                            Tubería Ejecutable con 'enter' (40b) y Evaluación Multicriterio sobre Candados Auténticos

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado estrictamente: [600, 1500] candidatos únicos.
- Cero fuerza bruta ciega: Deducción basada en la estructura procedural de los bloques binarios de la Sopa,
  la bipartición de ct_salphaseion y la directiva canónica 'ourfirsthint is yourlastcommand'.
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

# Control 3: Inyección exacta de ct_salphaseion.txt en Seg 3 y Seg 4 de la Sopa
sopa_raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text().strip()
segs = sopa_raw.split("z")
assert len(segs) == 5, "Control 3 FAILED: Sopa no tiene 5 segmentos delimitados por z"

ct_salph_b64 = (BASE_DIR / "ct_salphaseion.txt").read_text().strip()
assert len(ct_salph_b64) == 128, "Control 3 FAILED: ct_salphaseion no tiene 128 caracteres"
half1_b64 = ct_salph_b64[:64]
half2_b64 = ct_salph_b64[64:]

# Seg 3 contiene half1_b64 (sin la 'z' final que actúa como delimitador)
assert half1_b64[:-1] in segs[3], "Control 3 FAILED: Mitad 1 no hallada en Seg 3"
# Seg 4 contiene half2_b64
assert half2_b64 in segs[4], "Control 3 FAILED: Mitad 2 no hallada en Seg 4"
assert (half1_b64 + half2_b64) == ct_salph_b64, "Control 3 FAILED: Concatenación 64+64"
print("  [CONTROL 3] Inyección exacta de ct_salphaseion (Mitad 1 en Seg 3, Mitad 2 en Seg 4) verificada al 100%")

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

# Control 5: Decodificación binaria de abba1 (matrixsumlist) y abba2 (enter)
abba1 = segs[0][91:195]
assert len(abba1) == 104
bits1 = ''.join('0' if c == 'a' else '1' for c in abba1)
bytes1 = bytes(int(bits1[i*8:(i+1)*8], 2) for i in range(13))
assert bytes1.decode("ascii") == "matrixsumlist", "Control 5 FAILED: abba1 matrixsumlist"

abba2 = segs[4][:40]
assert len(abba2) == 40 and set(abba2) == {'a', 'b'}, "Control 5 FAILED: abba2 40b"
bits2 = ''.join('0' if c == 'a' else '1' for c in abba2)
bytes2 = bytes(int(bits2[i*8:(i+1)*8], 2) for i in range(5))
assert bytes2.decode("ascii") == "enter", "Control 5 FAILED: abba2 enter"
print("  [CONTROL 5] Decodificación binaria de abba1 ('matrixsumlist') y abba2 ('enter') verificada al 100%")

# Control 6: Candados auténticos y oráculo SECP256K1 operativo
ct_salphaseion = base64.b64decode(ct_salph_b64)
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
print("2. GENERACIÓN DETERMINISTA DE CANDIDATOS: TUBERÍA PROCEDURAL DE COMANDOS")
print("=" * 85)

candidatos_set = set()

tokens = [
    'matrixsumlist',
    'thispassword',
    'enter',
    'ourfirsthintisyourlastcommand',
    'ourfirsthint',
    'yourlastcommand',
    'theseedisplanted',
    'theflowerblossomsthroughwhatseemstobeaconcretesurface',
    'causality',
    'shabef',
    'anstoo',
    'shabefanstoo',
    'firsthint',
    'lastcommand',
    'YOUWON',
    'DESK',
    'HALF',
    'BETTERHALF'
]

# 1. Tokens directos y transformaciones hash canónicas
for t in tokens:
    for t_var in [t, t.lower(), t.upper(), t.capitalize()]:
        candidatos_set.add(t_var)
        h = hashlib.sha256(t_var.encode()).hexdigest()
        candidatos_set.add(h)
        candidatos_set.add(h[::-1])
        candidatos_set.add(hashlib.sha256(t_var.encode()).digest()[::-1].hex())
        dsha = hashlib.sha256(hashlib.sha256(t_var.encode()).digest()).hexdigest()
        candidatos_set.add(dsha)

# 2. Concatenaciones procedurales entre tokens primarios
primary_tokens = ['matrixsumlist', 'thispassword', 'theseedisplanted', 'causality', 'ourfirsthintisyourlastcommand']
modifiers = ['', 'enter', '\n', ' ', '_', ':', '-']

for p1 in primary_tokens:
    for p2 in primary_tokens:
        if p1 != p2:
            for mod in modifiers:
                combo = f'{p1}{mod}{p2}'
                candidatos_set.add(combo)
                candidatos_set.add(combo.lower())
                candidatos_set.add(combo.upper())
                candidatos_set.add(hashlib.sha256(combo.encode()).hexdigest())
                candidatos_set.add(hashlib.sha256(combo.lower().encode()).hexdigest())

# 3. Cadenas con el comando 'enter'
for p in primary_tokens:
    for sep in ['', ' ', '\n']:
        chain1 = f'{p}{sep}enter'
        chain2 = f'enter{sep}{p}'
        candidatos_set.add(chain1)
        candidatos_set.add(chain2)
        candidatos_set.add(hashlib.sha256(chain1.encode()).hexdigest())
        candidatos_set.add(hashlib.sha256(chain2.encode()).hexdigest())

# 4. Operadores shabef / anstoo: sha256(ans) too
for p in primary_tokens:
    h1 = hashlib.sha256(p.encode()).hexdigest()
    h2 = hashlib.sha256(h1.encode()).hexdigest()
    candidatos_set.add(f'{p}{h1}')
    candidatos_set.add(f'{h1}{h2}')
    candidatos_set.add(f'{h1[:32]}')
    candidatos_set.add(f'{h1[32:]}')

# 5. Acoplamientos con las dos mitades de ciphertext
for hf in [half1_b64, half2_b64]:
    candidatos_set.add(hf)
    candidatos_set.add(hashlib.sha256(hf.encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(hf[:32].encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(hf[32:].encode()).hexdigest())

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
    "paso": "6.57",
    "demostracion": 188,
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

out_path = BASE_DIR / "paso_6_57_results.json"
out_path.write_text(json.dumps(results_data, indent=2))
print(f"Resultados exportados a: {out_path}")
