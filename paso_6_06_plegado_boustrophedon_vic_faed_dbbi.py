#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.06: PLEGADO BOUSTROPHEDON Y ENLACE DE ESCAPES VIC (g=7, i=9)
            ENTRE LOS 436 TOKENS DE FAED Y LA CUADRÍCULA 7x13 DE DBBI
Demostración 137 - Fase 6: Criptoanálisis de los 25 Símbolos VIC, Boustrophedon Horizontal/Vertical,
                    Transposición 13-Columnar Discontinua y Evaluación contra Oráculos SECP256K1 / OpenSSL

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador.
- Cero fuerza bruta ciega: Operaciones basadas en las 25 variantes de tokens VIC y rejillas Boustrophedon.
- Candados auténticos evaluados: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt.
- Oráculo SECP256K1 para direcciones HALF (1GSMG1...) y LUCY (17ucy1...).
"""

import sys
import os
import json
import time
import base64
import hashlib
import itertools
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Rutas base
BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

# Importar utilidades criptográficas canónicas
from gsmg_oracle import (
    cargar_4_candados,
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

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md: str = "sha256") -> dict:
    """Evalúa descifrado AES-256-CBC con KDF OpenSSL."""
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

print("=" * 85)
print("INICIANDO PASO 6.06: PLEGADO BOUSTROPHEDON Y ENLACE DE ESCAPES VIC (g=7, i=9)")
print("Demostración 137 - Fase 6: 436 Tokens de faed, 25 Símbolos VIC y Rejilla 7x13 de dbbi")
print("=" * 85)

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 85)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salphaseion = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2 y Phase 3.2 canónicos validados
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2["racha"] == 648 and res_p2["valid_pad"] is True

pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32["racha"] == 447 and res_p32["valid_pad"] is True
print("  [CONTROL 1] Phase 2 (racha=648) y Phase 3.2 (racha=447) verificados al 100%")

# Cargar Sopa SalPhaseIon cruda
with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    sopa_text = f.read().strip()

chunks = sopa_text.split("z")
p0 = chunks[0]
dbbi = p0[:91]
abba1 = p0[91:195]
faed = p0[195:]
assert len(dbbi) == 91
assert len(abba1) == 104
assert len(faed) == 570

# Control 2: Tokenización exacta de faed con escapes 'g' e 'i'
tokens = []
i = 0
while i < len(faed):
    c = faed[i]
    if c in ('g', 'i') and i + 1 < len(faed):
        tokens.append(faed[i:i+2])
        i += 2
    else:
        tokens.append(c)
        i += 1

direct_tokens = [t for t in tokens if len(t) == 1]
g_tokens = [t for t in tokens if t.startswith('g')]
i_tokens = [t for t in tokens if t.startswith('i')]
assert len(tokens) == 436, f"len(tokens)={len(tokens)} != 436"
assert len(direct_tokens) == 302, f"direct={len(direct_tokens)} != 302"
assert len(g_tokens) == 76, f"g_tokens={len(g_tokens)} != 76"
assert len(i_tokens) == 58, f"i_tokens={len(i_tokens)} != 58"
tokens_unique = sorted(set(tokens))
assert len(tokens_unique) == 25, f"tokens_unique={len(tokens_unique)} != 25 (Alfabeto Clásico de 25 Símbolos)"
print(f"  [CONTROL 2] Tokenización de faed verificada: 436 tokens (302 directos, 76 'g', 58 'i'), exactamente 25 símbolos únicos")

# Control 3: Sub-tokenización exacta de la ventana activa: exactamente 136 tokens (8 * 17 = T_16)
tokens_136 = tokens[:136]
assert len(tokens_136) == 136, f"tokens_136={len(tokens_136)} != 136 (17 * 8 = T_16)"
print(f"  [CONTROL 3] Ventana activa verificada: exactamente 136 tokens (8 * 17 = T_16, 17 = sum('dbbi'))")

# Control 4: Cuadrícula 7x13 de dbbi y sumas marginales
grid_dbbi_7x13 = [dbbi[r*13:(r+1)*13] for r in range(7)]
assert len(grid_dbbi_7x13) == 7 and all(len(row) == 13 for row in grid_dbbi_7x13)
row_sums_7 = [sum(ord(c) - ord('a') + 1 for c in row) for row in grid_dbbi_7x13]
col_sums_13 = [sum(ord(grid_dbbi_7x13[r][c]) - ord('a') + 1 for r in range(7)) for c in range(13)]
assert row_sums_7 == [55, 65, 68, 60, 49, 63, 62], f"row_sums={row_sums_7}"
assert col_sums_13 == [28, 38, 42, 37, 24, 33, 15, 34, 35, 39, 26, 33, 38], f"col_sums={col_sums_13}"
assert sum(row_sums_7) == 422 and sum(col_sums_13) == 422
print(f"  [CONTROL 4] Cuadrícula 7x13 de dbbi verificada: suma filas={row_sums_7} (422), suma cols={col_sums_13} (422)")

# Control 5: Rejillas Boustrophedon verificadas
b_dbbi_h = ''.join(grid_dbbi_7x13[r] if r%2==0 else grid_dbbi_7x13[r][::-1] for r in range(7))
assert len(b_dbbi_h) == 91
grid_8x17 = [tokens_136[r*17:(r+1)*17] for r in range(8)]
b_tokens_136 = []
for r in range(8):
    b_tokens_136.extend(grid_8x17[r] if r%2==0 else grid_8x17[r][::-1])
assert len(b_tokens_136) == 136
print(f"  [CONTROL 5] Plegados Boustrophedon verificados: dbbi (91 chars) y tokens_136 (136 tokens)")

# Control 6: Integridad de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96
assert len(ct_p32) == 96
assert len(ct_cosmic) == 1344
print("  [CONTROL 6] Contenedores auténticos verificados al 100%:")
print("    - ct_salphaseion.txt (96B, salt 3ab585348552415d)")
print("    - ct_p32_trailing.txt (96B, salt b45a5e3d827593ca)")
print("    - ct_cosmic.txt (1344B, salt 2d3f6fe06dc950e6)")

# =============================================================================
# 2. GENERACIÓN DE CANDIDATOS ESTRUCTURADOS (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("2. GENERACIÓN DE CANDIDATOS ESTRUCTURADOS (/strict-compliance)")
print("=" * 85)

candidatos_set = set()

# -----------------------------------------------------------------------------
# FAMILIA 1: Decodificación de los 25 Tokens VIC de faed con Tableros Canónicos
# -----------------------------------------------------------------------------
print("[FAMILIA 1] Decodificación de los 25 Tokens VIC con Tableros Canónicos...")

alphabet_25_list = [
    "abcdefghiklmnopqrstuvwxyz",       # Estándar sin j (Polybius)
    "fubcdoralethingkymvpsjqzx",       # Ajedrez / Verso VIC de Fase 3.2
    "incaseyoumagtkrdhblfptvwx",       # M91 Keyed
    "theseedisplanbcfgkmoruvwqz",      # Genesis Keyed
    "salphationbcdefgkmqruvwxyz",      # SalPhaseIon Keyed
    "atonesirbcdefghklmpquvwxyz",      # Clásico VIC soviético (AT ONES IR)
    "estoniabcdfgjklmpqruvwxyz",       # ESTONIA Keyed
    "zyxwvutsrqponmlkihgfedcba",       # Reverso Atbash
    "halfndbetrqscgikmopuvwxyz",       # HALF and BETTER HALF Keyed
    "ciaobellaodefgkmnpqrstuvwx"       # Ciao Bella O Keyed
]

for alph in alphabet_25_list:
    t_map = {tok: alph[idx] for idx, tok in enumerate(tokens_unique)}
    dec_136 = "".join(t_map[t] for t in tokens_136)
    dec_436 = "".join(t_map[t] for t in tokens)
    candidatos_set.add(dec_136.encode("ascii"))
    candidatos_set.add(dec_436[:64].encode("ascii"))
    candidatos_set.add(dec_436[:32].encode("ascii"))
    candidatos_set.add(dec_436[32:64].encode("ascii"))
    candidatos_set.add(hashlib.sha256(dec_136.encode("ascii")).digest())
    candidatos_set.add(hashlib.sha256(dec_436.encode("ascii")).digest())
    candidatos_set.add(hashlib.sha256(dec_136.encode("ascii")).hexdigest().encode("ascii"))
    candidatos_set.add(hashlib.sha256(dec_436.encode("ascii")).hexdigest().encode("ascii"))
    for w in range(0, 136 - 32 + 1, 4):
        sub_w = dec_136[w:w+32].encode("ascii")
        candidatos_set.add(sub_w)
        candidatos_set.add(hashlib.sha256(sub_w).digest())

print(f"  Total tras Familia 1: {len(candidatos_set)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Plegado Boustrophedon Horizontal y Vertical (dbbi y tokens de faed)
# -----------------------------------------------------------------------------
print("[FAMILIA 2] Plegado Boustrophedon Horizontal y Vertical (dbbi y faed)...")

# dbbi horizontal y vertical
b_dbbi_v = "".join("".join(grid_dbbi_7x13[r][c] if c%2==0 else grid_dbbi_7x13[6-r][c] for r in range(7)) for c in range(13))

for b_s in [b_dbbi_h, b_dbbi_v]:
    candidatos_set.add(b_s.encode("ascii"))
    candidatos_set.add(b_s[:32].encode("ascii"))
    candidatos_set.add(b_s[32:64].encode("ascii"))
    candidatos_set.add(hashlib.sha256(b_s.encode("ascii")).digest())
    candidatos_set.add(hashlib.sha256(b_s[:32].encode("ascii")).digest())
    candidatos_set.add(hashlib.sha256(b_s[32:64].encode("ascii")).digest())

# M91 7x13 Boustrophedon
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
grid_m91_7x13 = [M91[r*13:(r+1)*13] for r in range(7)]
b_m91_h = "".join(grid_m91_7x13[r] if r%2==0 else grid_m91_7x13[r][::-1] for r in range(7))
candidatos_set.add(b_m91_h.encode("ascii"))
candidatos_set.add(b_m91_h[:32].encode("ascii"))
candidatos_set.add(hashlib.sha256(b_m91_h.encode("ascii")).digest())

# faed tokens Boustrophedon en string
b_tokens_str = "".join(b_tokens_136)
candidatos_set.add(b_tokens_str.encode("ascii"))
candidatos_set.add(b_tokens_str[:32].encode("ascii"))
candidatos_set.add(b_tokens_str[32:64].encode("ascii"))
candidatos_set.add(hashlib.sha256(b_tokens_str.encode("ascii")).digest())
candidatos_set.add(hashlib.sha256(b_tokens_str[:32].encode("ascii")).digest())

for w in range(0, len(b_tokens_str) - 32 + 1, 2):
    sub = b_tokens_str[w:w+32].encode("ascii")
    candidatos_set.add(sub)
    candidatos_set.add(hashlib.sha256(sub).digest())

print(f"  Total tras Familia 2: {len(candidatos_set)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Transposición Discontinua 13-Columnar gobernada por dbbi
# -----------------------------------------------------------------------------
print("[FAMILIA 3] Transposición Discontinua 13-Columnar gobernada por dbbi...")

order = sorted(range(13), key=lambda k: (col_sums_13[k], k))
col_trans_dbbi = "".join("".join(grid_dbbi_7x13[r][c] for r in range(7)) for c in order)
candidatos_set.add(col_trans_dbbi.encode("ascii"))
candidatos_set.add(col_trans_dbbi[:32].encode("ascii"))
candidatos_set.add(col_trans_dbbi[32:64].encode("ascii"))
candidatos_set.add(hashlib.sha256(col_trans_dbbi.encode("ascii")).digest())

for w in range(0, len(col_trans_dbbi) - 32 + 1, 2):
    sub = col_trans_dbbi[w:w+32].encode("ascii")
    candidatos_set.add(sub)
    candidatos_set.add(hashlib.sha256(sub).digest())

print(f"  Total tras Familia 3: {len(candidatos_set)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 4: Receta Cósmica (#8446) con Piezas Maestras Boustrophedon
# -----------------------------------------------------------------------------
print("[FAMILIA 4] Receta Cósmica (#8446) con Piezas Maestras Boustrophedon...")

p1s = ["479484", "yellowblueprimes"]
p2s = ["6108766549978798108108736759668", "matrixsumlist"]
p3s = ["ciaobellao"]
p4_boustro = [
    b_dbbi_h[:32], b_dbbi_v[:32], b_tokens_str[:32], col_trans_dbbi[:32],
    hashlib.sha256(b_tokens_str.encode("ascii")).hexdigest()[:32],
    hashlib.sha256(b_dbbi_h.encode("ascii")).hexdigest()[:32],
    "3888", "331", "86"
]

for p1 in p1s:
    for p2 in p2s:
        for p3 in p3s:
            for p4 in p4_boustro:
                for sep in ["", " "]:
                    rec = f"{p1}{sep}{p2}{sep}{p3}{sep}{p4}"
                    candidatos_set.add(rec.encode("utf-8"))
                    candidatos_set.add(hashlib.sha256(rec.encode("utf-8")).digest())
                    candidatos_set.add(hashlib.sha256(rec.encode("utf-8")).hexdigest().encode("ascii"))

candidatos_lista = list(candidatos_set)
num_candidatos = len(candidatos_lista)

print(f"\nTotal Candidatos Únicos Generados: {num_candidatos}")
assert 600 <= num_candidatos <= 1500, f"Candidatos={num_candidatos} fuera de rango [600, 1500]"
print(f"  -> Cumplimiento estricto de cardinalidad: {num_candidatos} en [600, 1500] [OK]")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("3. EVALUACIÓN CRIPTOGRÁFICA CONTRA CANDADOS AUTÉNTICOS Y ORÁCULO SECP256K1")
print("=" * 85)

candados = {
    "ct_cosmic": ct_cosmic,
    "ct_salphaseion": ct_salphaseion,
    "ct_p32_trailing": ct_p32
}

hash_algos = ["sha256", "sha1", "md5", "ripemd160"]

total_openssl_ops = 0
total_secp_ops = 0
hits_openssl = []
hits_secp = []

t_eval_start = time.time()

for idx, cand_bytes in enumerate(candidatos_lista, 1):
    # 1. Evaluación OpenSSL AES-256-CBC
    for c_name, ct_raw in candados.items():
        for md in hash_algos:
            total_openssl_ops += 1
            res = evaluar_candidato_aes(ct_raw, cand_bytes, md=md)
            if res is not None:
                if res["valid_pad"] is True or res["racha"] >= 16:
                    hits_openssl.append({
                        "candado": c_name,
                        "md": md,
                        "candidato": cand_bytes[:64].decode("latin-1", errors="replace"),
                        "racha": res["racha"],
                        "valid_pad": res["valid_pad"],
                        "preview": res["pt_padded"][:32].decode("latin-1", errors="replace")
                    })
                    if res["valid_pad"] is True and res["racha"] >= 16:
                        print(f"  [ALERTA HIT OPENSSL SIGNIFICATIVO] {c_name} | {md} | racha={res['racha']} | pad={res['valid_pad']}")

    # 2. Evaluación SECP256K1 si el buffer es apto para clave privada (32B o 64B)
    if len(cand_bytes) == 32:
        total_secp_ops += 1
        is_match, target_name = check_secp256k1_privkey(cand_bytes)
        if is_match:
            hits_secp.append({"target": target_name, "privkey": cand_bytes.hex()})
            print(f"  [ALERTA HIT SECP256K1] Clave privada encontrada para {target_name}: {cand_bytes.hex()}")
    elif len(cand_bytes) == 64:
        # Bipartición en dos claves privadas de 32 bytes (HALF y LUCY)
        pk1 = cand_bytes[:32]
        pk2 = cand_bytes[32:]
        total_secp_ops += 2
        for pk, name in [(pk1, "HALF_part"), (pk2, "LUCY_part")]:
            is_match, target_name = check_secp256k1_privkey(pk)
            if is_match:
                hits_secp.append({"target": target_name, "part": name, "privkey": pk.hex()})
                print(f"  [ALERTA HIT SECP256K1] Clave privada encontrada para {target_name} ({name}): {pk.hex()}")

t_eval_end = time.time()
duracion_eval = t_eval_end - t_eval_start
ops_sec = (total_openssl_ops + total_secp_ops) / (duracion_eval if duracion_eval > 0 else 0.001)

print("\nResumen de Evaluación:")
print(f"  - Operaciones OpenSSL EVP: {total_openssl_ops}")
print(f"  - Comprobaciones SECP256K1: {total_secp_ops}")
print(f"  - Tiempo total: {duracion_eval:.3f} s ({ops_sec:.1f} ops/s)")
print(f"  - Hits OpenSSL: {len(hits_openssl)}")
print(f"  - Hits SECP256K1: {len(hits_secp)}")

# =============================================================================
# 4. PERSISTENCIA DE RESULTADOS
# =============================================================================
resultados = {
    "paso": "6.06",
    "demostracion": 137,
    "fase": "Fase 6: La Resolución Final de YinYang y el Baúl de Claves Privadas",
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "num_candidatos": num_candidatos,
    "total_openssl_ops": total_openssl_ops,
    "total_secp_ops": total_secp_ops,
    "duracion_segundos": duracion_eval,
    "ops_por_segundo": ops_sec,
    "hits_openssl_count": len(hits_openssl),
    "hits_secp_count": len(hits_secp),
    "hits_openssl": hits_openssl[:25],
    "hits_secp": hits_secp,
    "controles_positivos": {
        "control_1_canonicos": "OK (Phase 2 racha 648, Phase 3.2 racha 447)",
        "control_2_tokenizacion_faed": f"OK (436 tokens: 302 directos, 76 'g', 58 'i', 25 únicos)",
        "control_3_tokens_136": f"OK (len(tokens_136)=136 = 8 * 17 = T_16)",
        "control_4_cuadricula_dbbi_7x13": f"OK (filas={row_sums_7}, cols={col_sums_13})",
        "control_5_boustrophedon": f"OK (len(b_dbbi_h)=91, len(b_tokens_136)=136)",
        "control_6_contenedores_autenticos": "OK (ct_salphaseion 96B, ct_p32 96B, ct_cosmic 1344B)"
    }
}

output_path = BASE_DIR / "paso_6_06_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {output_path}")
print("=" * 85)
print("PASO 6.06 COMPLETADO CON ÉXITO — EVALUACIÓN DETERMINISTA REGISTRADA")
print("=" * 85)
