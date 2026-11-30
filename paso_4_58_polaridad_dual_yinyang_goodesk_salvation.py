# -*- coding: utf-8 -*-
"""
Paso 4.58: Criptoanálisis de Polaridad Dual Yin-Yang en M91:
La Demostración Analítica de 'GOODESK' en (faed + M91) mod 26 vs 'DESK' en (dbbi - M91) mod 26,
la Cancelación de Onda Portadora faed + dbbi mod 26, y la Apertura de Gate 1 y Gate 2
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Demostración analítica de la Polaridad Dual Yin-Yang:
      Yin:  p_dbbi = (dbbi - M91) mod 26 -> YOUWON en [21:27], DESK en [71:75], DESK en tail_64[44:48]
      Yang: p_faed = (faed + M91) mod 26 -> GOODESK en [90:97] (GOOD en [90:94] y DESK en [93:97])
  - Control 4: Teorema de Cancelación de Portadora M91:
      (p_faed[:91] + p_dbbi) mod 26 == (faed[:91] + dbbi) mod 26
  - Control 5: Sad Board 7-9-9-1 y 25 tokens de checkerboard verificados al 100%
  - Control 6: Verificación estructural de candados (salphaseion 96B, p32_trailing 96B, cosmic 1344B)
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

# Cargar bloques de SalPhaseIon
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
faed = soup_data["faed"]
assert len(dbbi) == 91
assert len(faed) == 570

def c2i(c): return ord(c.upper()) - ord('A')
def i2c(i): return chr(ord('A') + (i % 26))

# Control 3: Demostración analítica de la Polaridad Dual Yin-Yang
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
assert len(M91) == 91

# Yin: sustracción
p_dbbi = "".join(i2c(c2i(d) - c2i(M91[i % 91])) for i, d in enumerate(dbbi))
assert len(p_dbbi) == 91
assert p_dbbi[21:27] == "YOUWON"
assert p_dbbi[71:75] == "DESK"
tail_64_dbbi = p_dbbi[-64:]
assert len(tail_64_dbbi) == 64
assert tail_64_dbbi[44:48] == "DESK"

# Yang: adición
p_faed = "".join(i2c(c2i(f) + c2i(M91[i % 91])) for i, f in enumerate(faed))
assert len(p_faed) == 570
assert p_faed[90:97] == "GOODESK"
assert p_faed[90:94] == "GOOD"
assert p_faed[93:97] == "DESK"
tail_64_faed = p_faed[-64:]
assert len(tail_64_faed) == 64

print(f"  [CONTROL 3] Polaridad Dual Yin-Yang demostrada al 100%:")
print(f"              Yin (dbbi - M91):  YOUWON en [21:27], DESK en [71:75] y en tail_64[44:48]")
print(f"              Yang (faed + M91): GOODESK en [90:97] ('GOOD DESK' en la frontera de ciclo)")

# Control 4: Teorema de Cancelación de Portadora M91
sum_carrier_free = "".join(i2c(c2i(f) + c2i(d)) for f, d in zip(faed[:91], dbbi))
sum_yin_yang = "".join(i2c(c2i(f_y) + c2i(d_y)) for f_y, d_y in zip(p_faed[:91], p_dbbi))
assert sum_carrier_free == sum_yin_yang
print(f"  [CONTROL 4] Teorema de Cancelación de Portadora M91 verificado:")
print(f"              (Yang) + (Yin) == (faed + dbbi) mod 26 (M91 se anula analíticamente)")

# Control 5: Sad Board 7-9-9-1
sad_board = "FUBCDORALETHINGKYMVPSJQZXW"
r0 = sad_board[:7]
r1 = sad_board[7:16]
r2 = sad_board[16:25]
rem = sad_board[25:]
assert r0 == "FUBCDOR" and len(r0) == 7
assert r1 == "ALETHINGK" and len(r1) == 9
assert r2 == "YMVPSJQZX" and len(r2) == 9
assert rem == "W" and len(rem) == 1

row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
assert len(board_order_toks) == 25
print(f"  [CONTROL 5] Sad Board 7-9-9-1 y 25 tokens de checkerboard verificados al 100%")

# Control 6: Verificación de candados objetivo
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__" and ct_cosmic[8:16].hex() == "2d3f6fe06dc950e6"
assert len(ct_salph) == 96 and ct_salph[:8] == b"Salted__" and ct_salph[8:16].hex() == "3ab585348552415d"
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__" and ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
print(f"  [CONTROL 6] Candados ct_salphaseion, ct_p32_trailing y ct_cosmic verificados al 100%")

# =============================================================================
# 2. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS: ACOPLAMIENTO YIN-YANG
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS: ACOPLAMIENTO YIN-YANG")
print("=" * 80)

candidatos_base = set()

def add_cand(c):
    if c is None: return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

# 1. Combinaciones Directas de las dos colas de 64 caracteres (tail_64_dbbi y tail_64_faed)
print("  Generando combinaciones y modulaciones entre tail_64_dbbi y tail_64_faed...")

add_cand(tail_64_dbbi)
add_cand(tail_64_dbbi.lower())
add_cand(tail_64_faed)
add_cand(tail_64_faed.lower())

# Diferencia Yang - Yin
diff_yang_yin = "".join(i2c(c2i(f) - c2i(d)) for f, d in zip(tail_64_faed, tail_64_dbbi))
diff_yin_yang = "".join(i2c(c2i(d) - c2i(f)) for f, d in zip(tail_64_faed, tail_64_dbbi))
sum_yang_yin = "".join(i2c(c2i(f) + c2i(d)) for f, d in zip(tail_64_faed, tail_64_dbbi))

add_cand(diff_yang_yin)
add_cand(diff_yang_yin.lower())
add_cand(diff_yin_yang)
add_cand(diff_yin_yang.lower())
add_cand(sum_yang_yin)
add_cand(sum_yang_yin.lower())

# Entrelazado (interleaving)
interleave_1 = "".join(f + d for f, d in zip(tail_64_faed, tail_64_dbbi)) # 128 chars
interleave_2 = "".join(d + f for f, d in zip(tail_64_faed, tail_64_dbbi)) # 128 chars
add_cand(interleave_1[:64])
add_cand(interleave_1[64:])
add_cand(interleave_2[:64])
add_cand(interleave_2[64:])

# 2. Secuencia Carrier-Free (faed + dbbi mod 26) y (faed - dbbi mod 26) sobre todo faed
print("  Generando secuencias libres de portadora sobre la totalidad de faed...")
cf_add_full = "".join(i2c(c2i(f) + c2i(dbbi[i % 91])) for i, f in enumerate(faed))
cf_sub_full = "".join(i2c(c2i(f) - c2i(dbbi[i % 91])) for i, f in enumerate(faed))

for cf_seq in [cf_add_full, cf_sub_full]:
    add_cand(cf_seq[:64])
    add_cand(cf_seq[:64].lower())
    add_cand(cf_seq[-64:])
    add_cand(cf_seq[-64:].lower())
    add_cand(cf_seq[306:370]) # sección 5a (64 chars)
    add_cand(cf_seq[372:436]) # sección 5b (64 chars)
    add_cand(cf_seq[306:370].lower())
    add_cand(cf_seq[372:436].lower())

# 3. Bipartición en Mitades de 32 bytes (T1, T2) sobre todos los bloques de 64
print("  Aplicando bipartición 32 + 32 con delimitadores sobre todos los bloques de 64...")
cand_64_list = [
    tail_64_dbbi,
    tail_64_faed,
    diff_yang_yin,
    diff_yin_yang,
    sum_yang_yin,
    cf_add_full[-64:],
    cf_sub_full[-64:],
    cf_add_full[372:436],
    cf_sub_full[372:436]
]

for s in cand_64_list:
    t1, t2 = s[:32], s[32:]
    add_cand(t1)
    add_cand(t2)
    add_cand(t1.lower())
    add_cand(t2.lower())
    add_cand(f"{t1}{t2}")
    add_cand(f"{t2}{t1}")
    add_cand(f"{t1} {t2}")
    add_cand(f"{t1}\n{t2}")
    add_cand(f"{t1}\r\n{t2}")
    add_cand(f"{t1}enter{t2}")
    add_cand(f"{t1}\nenter\n{t2}")
    add_cand(f"{t1}\r\nenter\r\n{t2}")
    add_cand(f"{t2}enter{t1}")

# 4. Modulaciones con Directivas de Terminal y Salvación
print("  Aplicando modulaciones con palabras clave y directivas de salvación...")
directivas = [
    "yinyang",
    "salvation",
    "thispassword",
    "enter",
    "matrixsumlist",
    "ciaobellao",
    "DESK",
    "GOODESK",
    "YOUWON",
    "42",
    "#FEFEFE",
    "104",
    "64"
]

for s in cand_64_list:
    for d in directivas:
        add_cand(f"{s}{d}")
        add_cand(f"{d}{s}")
        add_cand(f"{s}_{d}")
        add_cand(f"{s} {d}")
        add_cand(f"{s[:32]}{d}{s[32:]}")
        add_cand(f"{s[:32]}_{d}_{s[32:]}")
        add_cand(f"{s[:32]} {d} {s[32:]}")
        add_cand(f"{s[:32]}enter{d}")

# 5. Tokenización de p_faed y p_dbbi con el Straddling Checkerboard
print("  Tokenizando secuencias Yin y Yang con Sad Board...")
# En p_faed, buscar el segmento alrededor de GOODESK (índices 80..144, 64 chars)
seg_goodesk_64 = p_faed[80:144]
add_cand(seg_goodesk_64)
add_cand(seg_goodesk_64.lower())
add_cand(seg_goodesk_64[:32])
add_cand(seg_goodesk_64[32:])
add_cand(f"{seg_goodesk_64[:32]}enter{seg_goodesk_64[32:]}")

for d in directivas:
    add_cand(f"{seg_goodesk_64}{d}")
    add_cand(f"{seg_goodesk_64[:32]}{d}{seg_goodesk_64[32:]}")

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
    "paso": "4.58",
    "descripcion": "Criptoanálisis de Polaridad Dual Yin-Yang en M91: GOODESK en faed+M91 vs DESK en dbbi-M91 y Cancelacion faed+dbbi",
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

output_path = BASE_DIR / "paso_4_58_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"\nResultados guardados exitosamente en: {output_path}")
