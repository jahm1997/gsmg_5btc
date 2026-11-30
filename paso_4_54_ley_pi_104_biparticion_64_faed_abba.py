# -*- coding: utf-8 -*-
"""
Paso 4.54: Criptoanálisis de la Ley Universal pi(570) = 104, pi(91) = 24 y pi(661) = 121:
La Bipartición 104 - 40 = 64 de faed, la Interacción con abba1 (104 bits) y abba2 (40 bits, enter),
y la Extracción de la Clave de 64 Bytes de Salvación ('yinyang')
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Demostración matemática analítica de la Ley pi(x):
      pi(len(faed)) = pi(570) = 104 (#FEFEFE = 104 = len(abba1))
      pi(len(dbbi)) = pi(91) = 24 (24 celdas Génesis)
      pi(len(dbbi)+len(faed)) = pi(661) = 121 (11^2)
      pi(tokens(faed)) = pi(436) = 84 (2 * 42)
      len(abba1) - len(abba2) = 104 - 40 = 64 bytes/bits
  - Control 4: Verificación estructural de ct_cosmic.txt (1344B binario, salt 2d3f6fe06dc950e6, 83 bloques AES)
  - Control 5: Verificación byte a byte de ct_salphaseion.txt y ct_p32_trailing.txt
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import itertools

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md="sha256", key_len=32, iv_len=16):
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md="sha256"):
    if len(ct_raw) < 16 or ct_raw[:8] != b"Salted__":
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    key, iv = openssl_kdf(password_bytes, salt, md=md, key_len=32, iv_len=16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    try:
        pt_padded = decryptor.update(ciphertext) + decryptor.finalize()
    except Exception:
        return None
    if not pt_padded:
        return None
    pad_len = pt_padded[-1]
    pt_unpadded = None
    valid_pad = False
    if 1 <= pad_len <= 16:
        if pt_padded[-pad_len:] == bytes([pad_len] * pad_len):
            pt_unpadded = pt_padded[:-pad_len]
            valid_pad = True
    racha = 0
    max_racha = 0
    for b in pt_padded:
        if 32 <= b <= 126 or b in (9, 10, 13):
            racha += 1
            if racha > max_racha:
                max_racha = racha
        else:
            racha = 0
    return {
        "pt_padded": pt_padded,
        "pt_unpadded": pt_unpadded,
        "valid_pad": valid_pad,
        "racha": max_racha,
        "md": md
    }

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_trail = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648 and res_p2.get("valid_pad")
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, padding válido")

# Control 2: Phase 3.2
pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447 and res_p32.get("valid_pad")
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, padding válido")

# Control 3: Demostración matemática analítica de la Ley pi(x)
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0: return False
    return True

with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
faed = soup_data["faed"]
abba1 = soup_data["abba1"]
abba2 = "abbaabababbabbbaabbbabaaabbaabababbbaaba"

assert len(dbbi) == 91
assert len(faed) == 570
assert len(abba1) == 104
assert len(abba2) == 40

# Ley pi(x)
pi_91 = len([p for p in range(1, 92) if is_prime(p)])
pi_570 = len([p for p in range(1, 571) if is_prime(p)])
pi_661 = len([p for p in range(1, 662) if is_prime(p)])
pi_436 = len([p for p in range(1, 437) if is_prime(p)])

assert pi_91 == 24
assert pi_570 == 104
assert pi_661 == 121
assert pi_436 == 84
assert len(abba1) - len(abba2) == 64

print(f"  [CONTROL 3] Ley pi(x) demostrada:")
print(f"              pi(len(faed)) = pi(570) = {pi_570} == len(abba1) (104 bits) == #FEFEFE")
print(f"              pi(len(dbbi)) = pi(91) = {pi_91} == 24 celdas Génesis (15 Blue + 9 Yellow)")
print(f"              pi(661) = {pi_661} == 11^2")
print(f"              pi(436) = {pi_436} == 2 * 42")
print(f"              Bipartición: len(abba1) - len(abba2) = 104 - 40 = 64 (payload Gate 1 y Gate 2)")

# Control 4: ct_cosmic.txt estructural
assert len(ct_cosmic) == 1344
assert ct_cosmic[:8] == b"Salted__"
assert ct_cosmic[8:16].hex() == "2d3f6fe06dc950e6"
print(f"  [CONTROL 4] ct_cosmic.txt verificado -> 1344B, salt 2d3f6fe06dc950e6, 83 bloques AES")

# Control 5: ct_salphaseion y ct_p32_trailing
assert len(ct_salph) == 96 and ct_salph[:8] == b"Salted__" and ct_salph[8:16].hex() == "3ab585348552415d"
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__" and ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
print(f"  [CONTROL 5] ct_salphaseion y ct_p32_trailing verificados al 100%")

# =============================================================================
# 2. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS: BIPARTICIÓN 104 - 40 = 64 DE FAED
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS: BIPARTICIÓN 104 - 40 = 64 DE FAED")
print("=" * 80)

candidatos_base = set()

def add_cand(c):
    if c is None: return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

# 1. Extracción de los 104 caracteres primos de faed
primes_faed_104 = [p for p in range(1, 571) if is_prime(p)]
chars_104_faed = "".join(faed[p-1] for p in primes_faed_104)
assert len(chars_104_faed) == 104

add_cand(chars_104_faed)
add_cand(chars_104_faed.upper())

# 2. Ventanas deslizantes de 64 caracteres sobre chars_104_faed (104 - 64 + 1 = 41 ventanas)
for offset in range(0, 104 - 63):
    w64 = chars_104_faed[offset:offset+64]
    add_cand(w64)
    add_cand(w64.upper())
    
    # Bipartición en dos mitades de 32 bytes (T1, T2)
    t1 = w64[:32]
    t2 = w64[32:]
    add_cand(t1)
    add_cand(t2)
    add_cand(f"{t1}{t2}")
    add_cand(f"{t2}{t1}")
    add_cand(f"{t1} {t2}")
    add_cand(f"{t1}\n{t2}")
    add_cand(f"{t1}\r\n{t2}")
    add_cand(f"{t1}enter{t2}")
    add_cand(f"{t1}\nenter\n{t2}")
    add_cand(f"{t1}\r\nenter\r\n{t2}")

# 3. Aplicación de la máscara de bits de abba1 (104 bits)
# abba1: 'a' -> '0', 'b' -> '1'
bits_abba1 = "".join("0" if c == "a" else "1" for c in abba1)
chars_sel_1 = "".join(ch for ch, b in zip(chars_104_faed, bits_abba1) if b == "1") # 56 chars
chars_sel_0 = "".join(ch for ch, b in zip(chars_104_faed, bits_abba1) if b == "0") # 48 chars

add_cand(chars_sel_1)
add_cand(chars_sel_0)
add_cand(f"{chars_sel_1}{chars_sel_0}")
add_cand(f"{chars_sel_0}{chars_sel_1}")
add_cand(f"{chars_sel_1}enter{chars_sel_0}")

# Inversión de bits ('a' -> '1', 'b' -> '0')
chars_inv_1 = "".join(ch for ch, b in zip(chars_104_faed, bits_abba1) if b == "0")
chars_inv_0 = "".join(ch for ch, b in zip(chars_104_faed, bits_abba1) if b == "1")
add_cand(chars_inv_1)
add_cand(chars_inv_0)

# 4. Decodificación de los 74 tokens con los tableros canónicos de ajedrez
tokens = []
i = 0
while i < len(chars_104_faed):
    c = chars_104_faed[i]
    if c in ("g", "i") and i + 1 < len(chars_104_faed):
        tokens.append(c + chars_104_faed[i+1])
        i += 2
    else:
        tokens.append(c)
        i += 1

assert len(tokens) == 74

# Tablero canónico Sad Board:
# Fila 0 (directos a..f, h, i):
# Escapes 'g' e 'i'
board_alphabets = [
    # Sad Board original
    "FUBCDORALETHINGKYMVPSJQZXW",
    "FUBCDORALETHIN",
    "NGKYMVPSJQZXW",
    # Alfabetos mnemónicos de espionaje VIC
    "ESTONIABCDFGHJKLMPQRUVWXYZ",
    "ETAOINSRBCDFGHJKLMPQUVWXYZ",
    "ATONESIRBCDFGHJKLMPQUVWXYZ",
    "SENORITABCDFGHJKLMPQUVWXYZ"
]

for board in board_alphabets:
    # Mapeo posicional directo de los 74 tokens
    # Mapear tokens a índices mod len(board)
    dec_74 = "".join(board[(ord(t[0]) - ord('a') + (ord(t[1]) - ord('a') if len(t) > 1 else 0)) % len(board)] for t in tokens)
    add_cand(dec_74)
    add_cand(dec_74.lower())
    
    # Extraer ventanas de 64 y 32 caracteres
    if len(dec_74) >= 64:
        for off in range(0, len(dec_74) - 63):
            w = dec_74[off:off+64]
            add_cand(w)
            add_cand(w.lower())
            add_cand(w[:32])
            add_cand(w[32:])

# 5. Modulaciones con Directivas de Terminal y Salvación
directivas = [
    "yinyang",
    "salvation",
    "thispassword",
    "enter",
    "matrixsumlist",
    "ciaobellao",
    "DESK",
    "42",
    "#FEFEFE",
    "104",
    "64"
]

for d in directivas:
    add_cand(f"{chars_104_faed[:64]}{d}")
    add_cand(f"{d}{chars_104_faed[:64]}")
    add_cand(f"{chars_104_faed[:64]}_{d}")
    add_cand(f"{chars_104_faed[:64]} {d}")
    add_cand(f"{chars_104_faed[:32]}{d}{chars_104_faed[32:64]}")

# 6. Conversión BigInt Decimal -> Hex -> Bytes sobre ventanas de chars_104_faed
m_map = {chr(ord('a') + i): str(i + 1) for i in range(9)}
m_map['o'] = '0'

for w_len in [29, 63, 64, 74]:
    sub_str = chars_104_faed[:w_len]
    try:
        dec_digits = "".join(m_map[c] for c in sub_str if c in m_map)
        h_val = hex(int(dec_digits))[2:]
        if len(h_val) % 2 != 0: h_val = '0' + h_val
        b_val = bytes.fromhex(h_val)
        add_cand(h_val)
        add_cand(b_val.hex())
        if len(b_val) >= 32:
            add_cand(b_val[:32].hex())
            add_cand(b_val[-32:].hex())
    except Exception:
        pass

print(f"  Total de candidatos base consolidados para evaluación: {len(candidatos_base)}")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1")
print("=" * 80)

total_cands = len(candidatos_base)
ops_openssl = 0
secp_evals = 0

hits_cosmic = []
hits_salphaseion = []
hits_p32 = []
secp_hits = []
secp_vistos = set()

def evaluar_secp(buf, origen=""):
    global secp_evals
    if not buf or len(buf) < 32:
        return
    for off in range(0, len(buf) - 31, 32):
        k = buf[off:off+32]
        if k not in secp_vistos:
            secp_vistos.add(k)
            secp_evals += 1
            hit, name = check_secp256k1_privkey(k)
            if hit:
                secp_hits.append({"source": f"{origen}:BE:off{off}", "target": name, "privkey_hex": k.hex()})
                print(f"\n  [$$$ HIT SECP256K1 ON-CHAIN $$$] {name} | {origen} off={off} | privkey={k.hex()}")
        k_le = k[::-1]
        if k_le not in secp_vistos:
            secp_vistos.add(k_le)
            secp_evals += 1
            hit_le, name_le = check_secp256k1_privkey(k_le)
            if hit_le:
                secp_hits.append({"source": f"{origen}:LE:off{off}", "target": name_le, "privkey_hex": k_le.hex()})
                print(f"\n  [$$$ HIT SECP256K1 ON-CHAIN (LE) $$$] {name_le} | {origen} off={off} | privkey={k_le.hex()}")

def expandir_shabef(cand: str):
    b = cand.encode("utf-8")
    h_sha = hashlib.sha256(b).digest()
    h_sha_hex_lower = h_sha.hex().encode("ascii")
    h_sha_hex_upper = h_sha.hex().upper().encode("ascii")
    h_sha_double = hashlib.sha256(hashlib.sha256(b).digest()).hexdigest().encode("ascii")
    h_md5_hex = hashlib.md5(b).hexdigest().encode("ascii")
    
    return [
        (h_sha_hex_lower, "sha256"),
        (h_sha_hex_upper, "sha256"),
        (h_sha, "sha256"),
        (h_sha_double, "sha256"),
        (b, "sha256"),
        (h_md5_hex, "md5"),
        (b, "md5"),
        (h_sha_hex_lower, "md5"),
        (h_sha, "md5"),
        (h_sha_double, "md5")
    ]

target_locks = [
    ("salphaseion", ct_salph),
    ("p32_trailing", ct_p32_trail),
    ("cosmic", ct_cosmic)
]

step_print = max(1, total_cands // 10)

for idx, cand in enumerate(candidatos_base):
    if idx % step_print == 0 or idx == total_cands - 1:
        elapsed = time.time() - t0
        speed = ops_openssl / max(0.001, elapsed)
        pct = (idx + 1) / total_cands * 100
        print(f"  Progreso: {idx + 1}/{total_cands} ({pct:.1f}%) | OpenSSL ops: {ops_openssl} | Vel: {speed:.1f} ops/s | SECP vistos: {len(secp_vistos)}")

    shabef_variants = expandir_shabef(cand)
    for pw_bytes, md in shabef_variants:
        ops_openssl += 1
        
        for lock_name, lock_ct in target_locks:
            res = evaluar_candidato_aes(lock_ct, pw_bytes, md=md)
            if res and res.get("valid_pad") and res.get("racha") >= 16:
                racha = res["racha"]
                pt = res["pt_unpadded"]
                hit_data = {
                    "lock": lock_name,
                    "cand": cand[:60],
                    "pw_bytes_hex": pw_bytes.hex()[:32],
                    "md": md,
                    "racha": racha,
                    "pt_len": len(pt),
                    "pt_preview": pt[:64].hex()
                }
                print(f"\n  [!!! HIT VALID PAD EN {lock_name.upper()} (RACHA={racha}) !!!]")
                print(f"      Cand: {cand[:60]}")
                print(f"      Plaintext preview: {pt[:64]}")
                
                if lock_name == "salphaseion":
                    hits_salphaseion.append(hit_data)
                elif lock_name == "p32_trailing":
                    hits_p32.append(hit_data)
                elif lock_name == "cosmic":
                    hits_cosmic.append(hit_data)
                
                evaluar_secp(pt, f"{lock_name}_pt")

    # Chequeo elíptico en SECP256K1 de candidatos directos
    h_cand = hashlib.sha256(cand.encode("utf-8")).digest()
    evaluar_secp(h_cand, f"sha256_cand:{cand[:12]}")

    if len(cand) == 64:
        try:
            raw_32 = bytes.fromhex(cand)
            evaluar_secp(raw_32, f"hex_cand:{cand[:12]}")
        except ValueError:
            pass

# =============================================================================
# 4. REPORTE Y PERSISTENCIA DE RESULTADOS
# =============================================================================
print("\n" + "=" * 80)
print("4. REPORTE Y PERSISTENCIA DE RESULTADOS")
print("=" * 80)

t_total = time.time() - t0
print(f"  Tiempo total: {t_total:.2f} s")
print(f"  Candidatos base evaluados en OpenSSL: {total_cands}")
print(f"  Operaciones OpenSSL ejecutadas: {ops_openssl}")
print(f"  Evaluaciones elípticas SECP256K1: {len(secp_vistos)}")
print(f"  Hits SalPhaseIon: {len(hits_salphaseion)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

results = {
    "paso": "4.54",
    "descripcion": "Criptoanálisis de la Ley pi(570)=104, pi(91)=24 y la Bipartición 104 - 40 = 64 de faed",
    "total_candidatos_base": total_cands,
    "total_evaluaciones_openssl": ops_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(t_total, 2)
}

output_path = BASE_DIR / "paso_4_54_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"\nResultados guardados exitosamente en: {output_path}")
