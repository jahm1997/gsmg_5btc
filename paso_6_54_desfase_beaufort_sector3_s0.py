#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.54: CRIPTOANÁLISIS DE DESFASE MODULAR DE BEAUFORT ENTRE SECTOR 3 TRANSPUESTO Y S0
           (THE SECTOR-3 TRANSPOSITION & S0 BEAUFORT OFFSET FUSION)
Demostración 185 - Fase 6: Fusión Modular Modulo 26 (Beaufort y Vigenère) entre los Vectores
                            Transpuestos de Sector 3 (128L) y los Flujos de Desfase de s0 (Sadboard 84L / 91L),
                            Evaluación de Claves Privadas SECP256K1 y Oráculo OpenSSL Multicriterio

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado estrictamente: [600, 1500] candidatos únicos.
- Cero fuerza bruta ciega: Deducción basada en la interacción de sustitución y transposición modular,
  combinando las rejillas de Sector 3 con el flujo s0 y las hipótesis de reversas SHA-256 canónicas.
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

# Control 2: Preimagen de Decentraland
url_target = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
msg_decentraland = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
assert hashlib.sha256(msg_decentraland.encode()).hexdigest() == url_target, "Control 2 FAILED"
print("  [CONTROL 2] Preimagen exacta de Decentraland verificada al 100%")

# Control 3: Geometría de Sector 3 Transpuesto (trans_16x8, trans_13, trans_14 de 128L)
sopa_raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text().strip()
p0 = sopa_raw.split("z")[0]
faed = p0[195:]
toks_faed = tokenize_2esc(faed, 'g', 'i')
sec3_toks = toks_faed[308:436]
assert len(sec3_toks) == 128, "Control 3 FAILED: Sector 3 longitud diverge de 128"

top_map = {'a':'I', 'b':'T', 'c':'A', 'd':'N', 'e':'E', 'f':'O', 'h':'S'}
rest_letters = [c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c not in 'ETANOIS' and c != 'J']
row_g = ['ga','gb','gc','gd','ge','gf','gg','gh','gi']
row_i = ['ia','ib','ic','id','ie','if','ig','ih','ii']
full_vic_map = dict(top_map)
for idx, k in enumerate(row_g):
    full_vic_map[k] = rest_letters[idx]
for idx, k in enumerate(row_i):
    full_vic_map[k] = rest_letters[9 + idx]

sec3_128L = ''.join(full_vic_map.get(t, '?') for t in sec3_toks)
assert len(sec3_128L) == 128 and '?' not in sec3_128L

# Transposición 16x8
grid_16x8 = [sec3_128L[r*8:(r+1)*8] for r in range(16)]
trans_16x8 = "".join("".join(grid_16x8[r][c] for r in range(16)) for c in range(8))
assert len(trans_16x8) == 128

# Transposición 13 columnas (FUBCDORALETHI)
key13 = "FUBCDORALETHI"
key_order13 = sorted(range(13), key=lambda i: key13[i])
col_lens13 = [10 if i < 11 else 9 for i in range(13)]
grid_13 = []
idx = 0
for r in range(10):
    row = []
    for c in range(13):
        if r < col_lens13[c]:
            row.append(sec3_128L[idx])
            idx += 1
        else:
            row.append('')
    grid_13.append(row)
trans_13 = "".join("".join(grid_13[r][c] for r in range(10) if grid_13[r][c] != '') for c in key_order13)
assert len(trans_13) == 128

# Transposición 14 columnas (FUBCDORA.LETHI)
key14 = "FUBCDORALETHIS"
key_order14 = sorted(range(14), key=lambda i: key14[i])
col_lens14 = [10 if i < 2 else 9 for i in range(14)]
grid_14 = []
idx = 0
for r in range(10):
    row = []
    for c in range(14):
        if r < col_lens14[c]:
            row.append(sec3_128L[idx])
            idx += 1
        else:
            row.append('')
    grid_14.append(row)
trans_14 = "".join("".join(grid_14[r][c] for r in range(10) if grid_14[r][c] != '') for c in key_order14)
assert len(trans_14) == 128
print("  [CONTROL 3] Geometría de Sector 3 Transpuesto (16x8, 13-col, 14-col) verificada al 100%")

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

# Control 5: Desfase canónico en s0 (YOU WON en 21..26 y DESK en 71..74, Delta=44=len(body_44))
dbbi = p0[:91]
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
s0 = ''.join(chr(97 + (ord(dbbi[i]) - ord('a') - (ord(m91[i]) - ord('A'))) % 26) for i in range(91))
assert s0[21:27] == "youwon" and s0[71:75] == "desk", "Control 5 FAILED: youwon o desk divergente"
delta_markers = 71 - 27
assert delta_markers == 44, "Control 5 FAILED: Delta entre youwon y desk diverge de 44"
print("  [CONTROL 5] s0 verificado: YOU WON (21..26), DESK (71..74) y Delta=44=len(body_44) al 100%")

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
print("2. GENERACIÓN DETERMINISTA DE CANDIDATOS: FUSIÓN BEAUFORT SECTOR 3 Y S0")
print("=" * 85)

vectors = [sec3_128L, trans_16x8, trans_13, trans_14]

s0_upper = s0.upper()
s0_84 = s0[:84].upper()
s0_youwon = (s0[21:] + s0[:21]).upper()
s0_desk = (s0[71:] + s0[:71]).upper()
s0_shift44 = (s0[44:] + s0[:44]).upper()

def extend(s: str, n: int = 128) -> str:
    return "".join(s[i % len(s)] for i in range(n))

keystreams = [
    extend(s0_upper),
    extend(s0_84),
    extend(s0_youwon),
    extend(s0_desk),
    extend(s0_shift44)
]

def beau1(k: str, v: str) -> str: # (K - V) mod 26
    return "".join(chr(65 + (ord(k[i]) - ord(v[i])) % 26) for i in range(len(v)))

def beau2(k: str, v: str) -> str: # (V - K) mod 26
    return "".join(chr(65 + (ord(v[i]) - ord(k[i])) % 26) for i in range(len(v)))

def vig(k: str, v: str) -> str: # (V + K) mod 26
    return "".join(chr(65 + (ord(v[i]) - 65 + ord(k[i]) - 65) % 26) for i in range(len(v)))

candidatos_set = set()

# Generación modular sobre vectores y keystreams
streams = []
for v in vectors:
    for k in keystreams:
        streams.append(beau1(k, v))
        streams.append(beau2(k, v))
        streams.append(vig(k, v))

for s in streams:
    # Tramo 2 (32B)
    t2 = s[16:48]
    candidatos_set.add(t2)
    candidatos_set.add(t2.lower())
    candidatos_set.add(hashlib.sha256(t2.encode()).hexdigest())
    candidatos_set.add(hashlib.sha256(t2.lower().encode()).hexdigest())
    
    # Bloques de 32B
    for b_idx in [0, 32, 64, 96]:
        b32 = s[b_idx:b_idx+32]
        candidatos_set.add(b32)
        candidatos_set.add(b32.lower())
    
    # Cabecera 16B
    candidatos_set.add(s[:16])
    candidatos_set.add(s[:16].lower())

# Hipótesis de frases canónicas del puzzle y hashes invertidos (little-endian / reversa)
quotes = [
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "A rose by any other name would smell as sweet",
    "A rose by any other name would smell as sweet.",
    "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks"
]

for q in quotes:
    for q_var in [q, q.lower(), q.upper()]:
        candidatos_set.add(q_var)
        h = hashlib.sha256(q_var.encode()).digest()
        h_hex = h.hex()
        candidatos_set.add(h_hex)
        candidatos_set.add(h_hex[::-1])
        candidatos_set.add(h[::-1].hex())
        dsha = hashlib.sha256(hashlib.sha256(q_var.encode()).digest()).digest()
        candidatos_set.add(dsha.hex())
        candidatos_set.add(dsha[::-1].hex())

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
    "paso": "6.54",
    "demostracion": 185,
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

out_path = BASE_DIR / "paso_6_54_results.json"
out_path.write_text(json.dumps(results_data, indent=2))
print(f"Resultados exportados a: {out_path}")
