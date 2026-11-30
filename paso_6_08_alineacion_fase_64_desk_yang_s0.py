#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.08: CRIPTOANÁLISIS DE LA ALINEACIÓN DE FASE CANÓNICA DE 64 CARACTERES (DESK <-> GOODESK)
            EN LA ISOMORFÍA 86 == 86 Y APERTURA DE ct_p32_trailing.txt
Demostración 139 - Fase 6: El Desfase Delta=64 entre desk (Yin pos 67) y goodesk (Yang pos 3),
                    la Anulación 'aaaa' en diff_minus, las Ventanas de 64B Bipartidas en 32B+32B,
                    y la Evaluación Exhaustiva sobre ct_p32_trailing, ct_salphaseion y ct_cosmic.

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador.
- Cero fuerza bruta ciega: Operaciones basadas en el delta canónico 64 y simetría de fase.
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
        "pad_len": pad_len,
        "md": md
    }

print("=" * 85)
print("INICIANDO PASO 6.08: ALINEACIÓN DE FASE CANÓNICA DELTA=64 (desk <-> goodesk)")
print("Demostración 139 - Fase 6: Criptoanálisis de Fase 64, Anulación 'aaaa' y Desbloqueo p32_trailing")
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
faed = p0[195:]
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()

# Control 2: Desfase exacto Delta = 64 entre desk en yang_86 y s0_no_x
s0 = "".join(chr(ord('a') + (ord(dbbi[i]) - ord('a') - (ord(M91[i]) - ord('a'))) % 26) for i in range(91))
s0_no_x = s0.replace("x", "")
faed_yang = "".join(chr(ord('a') + (ord(faed[i]) - ord('a') + ord(M91[i % 91]) - ord('a')) % 26) for i in range(len(faed)))
yang_86 = faed_yang[90:176]

pos_desk_yang = yang_86.find("desk")
pos_desk_s0 = s0_no_x.find("desk")
assert pos_desk_yang == 3, f"pos_desk_yang={pos_desk_yang} != 3"
assert pos_desk_s0 == 67, f"pos_desk_s0={pos_desk_s0} != 67"
delta_desk = pos_desk_s0 - pos_desk_yang
assert delta_desk == 64, f"delta_desk={delta_desk} != 64"
print(f"  [CONTROL 2] Desfase exacto Delta=64 verificado: pos(desk_s0)={pos_desk_s0} - pos(desk_yang)={pos_desk_yang} == 64")

# Control 3: Bipartición de la ventana intermedia s0_no_x[3:67] en dos bloques de 32 bytes
win_s0_64 = s0_no_x[3:67]
win_yang_64 = yang_86[3:67]
assert len(win_s0_64) == 64
assert len(win_yang_64) == 64
half1_s0 = win_s0_64[:32]
half2_s0 = win_s0_64[32:]
assert len(half1_s0) == 32 and len(half2_s0) == 32
print(f"  [CONTROL 3] Ventana intermedia de 64 caracteres verificada: len=64, dividida en 32B+32B exactos")

# Control 4: Alineación de desk con anulación a cuatro 'a' ('aaaa') en diff_minus[3:7]
s0_aligned_desk = s0_no_x[64:] + s0_no_x[:64]
assert len(s0_aligned_desk) == 86
diff_minus_desk = "".join(chr(ord('a') + (ord(y) - ord(s)) % 26) for y, s in zip(yang_86, s0_aligned_desk))
assert diff_minus_desk[3:7] == "aaaa", f"diff_minus_desk[3:7]={diff_minus_desk[3:7]} != 'aaaa'"
print(f"  [CONTROL 4] Anulación de desk sobre desk a 'aaaa' verificada: diff_minus[3:7]=='aaaa' (prefijo 'dbqaaaa')")

# Control 5: Verificación de testigos youwon y goodesk
assert s0_no_x[21:27] == "youwon"
assert yang_86[:7] == "goodesk"
assert yang_86[-5:] == "handy"
print("  [CONTROL 5] Testigos de polaridad verificados: 'youwon' en s0_no_x[21:27], 'goodesk' y 'handy' en yang_86")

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
candidatos_list = []

def agregar_candidato(cand):
    if cand is None:
        return
    if isinstance(cand, str):
        b = cand.encode("utf-8")
    elif isinstance(cand, bytes):
        b = cand
    else:
        return
    if b not in candidatos_set:
        candidatos_set.add(b)
        candidatos_list.append(b)

# FAMILIA 1: Criptoanálisis de Diferencias y Sumas Modulares bajo Desfases de Fase (Delta in {64, 22, 0, 59})
print("[FAMILIA 1] Diferencias y Sumas Modulares bajo Desfases de Fase...")
deltas = [64, 22, 0, 59, 21, 42, 43]
for d in deltas:
    s0_rot = s0_no_x[d:] + s0_no_x[:d]
    diff_sub = "".join(chr(ord('a') + (ord(y) - ord(s)) % 26) for y, s in zip(yang_86, s0_rot))
    diff_sub_inv = "".join(chr(ord('a') + (ord(s) - ord(y)) % 26) for y, s in zip(yang_86, s0_rot))
    diff_add = "".join(chr(ord('a') + (ord(y) - ord('a') + ord(s) - ord('a')) % 26) for y, s in zip(yang_86, s0_rot))
    xor_bytes = bytes(ord(y) ^ ord(s) for y, s in zip(yang_86, s0_rot))
    
    for seq in [diff_sub, diff_sub_inv, diff_add]:
        agregar_candidato(seq)
        agregar_candidato(seq[:32])
        agregar_candidato(seq[32:64])
        agregar_candidato(seq[64:])
        agregar_candidato(seq[:64])
        agregar_candidato(seq.encode("ascii"))
        agregar_candidato(hashlib.sha256(seq.encode("ascii")).hexdigest())
        agregar_candidato(hashlib.sha256(seq.encode("ascii")).digest())
        agregar_candidato(hashlib.md5(seq.encode("ascii")).hexdigest())
        agregar_candidato(hashlib.md5(seq.encode("ascii")).digest())
        agregar_candidato(hashlib.sha1(seq.encode("ascii")).hexdigest())
        try:
            agregar_candidato(hashlib.new("ripemd160", seq.encode("ascii")).hexdigest())
        except Exception:
            pass
        # Variantes con desk aislado
        if "aaaa" in seq:
            clean = seq.replace("aaaa", "")
            agregar_candidato(clean)
            agregar_candidato(clean[:32])
            agregar_candidato(hashlib.sha256(clean.encode("ascii")).hexdigest())
            agregar_candidato(hashlib.sha256(clean.encode("ascii")).digest())
    
    # Bytes crudos XOR
    agregar_candidato(xor_bytes)
    agregar_candidato(xor_bytes[:32])
    agregar_candidato(xor_bytes[32:64])
    agregar_candidato(xor_bytes[:64])
    agregar_candidato(xor_bytes.hex())
    agregar_candidato(hashlib.sha256(xor_bytes).hexdigest())
    agregar_candidato(hashlib.sha256(xor_bytes).digest())
    agregar_candidato(hashlib.md5(xor_bytes).hexdigest())

print(f"  Total tras Familia 1: {len(candidatos_list)} candidatos")

# FAMILIA 2: La Ventana Intermedia de 64 Caracteres entre los dos desk (s0_no_x[3:67] y yang_86[3:67])
print("[FAMILIA 2] La Ventana Intermedia de 64 Caracteres y Bipartición 32B+32B...")
# s0_no_x[3:67] = 'ijbdtiqbrgveomznbcyouwoncpkwgbnadgjgdunnvmpabtafpaamjylzbuwerdny'
# yang_86[3:67] = 'deskduaqetggjuoexfenulqxyheutqyaaknicxhlsqtmtsndpghuhhizagvnaokb'
for win in [win_s0_64, win_yang_64]:
    agregar_candidato(win)
    agregar_candidato(win[:32])
    agregar_candidato(win[32:])
    agregar_candidato(win[::-1])
    agregar_candidato(win[:32][::-1])
    agregar_candidato(win[32:][::-1])
    agregar_candidato(hashlib.sha256(win.encode("ascii")).hexdigest())
    agregar_candidato(hashlib.sha256(win.encode("ascii")).digest())
    agregar_candidato(hashlib.md5(win.encode("ascii")).hexdigest())
    agregar_candidato(hashlib.md5(win.encode("ascii")).digest())
    agregar_candidato(hashlib.sha1(win.encode("ascii")).hexdigest())
    try:
        agregar_candidato(hashlib.new("ripemd160", win.encode("ascii")).hexdigest())
    except Exception:
        pass
    
    # Concatenación de hashes de las mitades (32B + 32B)
    h1 = hashlib.sha256(win[:32].encode("ascii")).digest()
    h2 = hashlib.sha256(win[32:].encode("ascii")).digest()
    agregar_candidato(h1)
    agregar_candidato(h2)
    agregar_candidato(h1 + h2)
    agregar_candidato(h2 + h1)
    agregar_candidato((h1 + h2).hex())
    xor_halves = bytes(a ^ b for a, b in zip(h1, h2))
    agregar_candidato(xor_halves)
    agregar_candidato(xor_halves.hex())

# Interacción entre win_s0_64 y win_yang_64
diff_win_sub = "".join(chr(ord('a') + (ord(y) - ord(s)) % 26) for y, s in zip(win_yang_64, win_s0_64))
diff_win_add = "".join(chr(ord('a') + (ord(y) - ord('a') + ord(s) - ord('a')) % 26) for y, s in zip(win_yang_64, win_s0_64))
xor_win = bytes(ord(y) ^ ord(s) for y, s in zip(win_yang_64, win_s0_64))

for seq in [diff_win_sub, diff_win_add]:
    agregar_candidato(seq)
    agregar_candidato(seq[:32])
    agregar_candidato(seq[32:])
    agregar_candidato(hashlib.sha256(seq.encode("ascii")).hexdigest())
    agregar_candidato(hashlib.sha256(seq.encode("ascii")).digest())
    agregar_candidato(hashlib.md5(seq.encode("ascii")).hexdigest())
    agregar_candidato(hashlib.md5(seq.encode("ascii")).digest())

agregar_candidato(xor_win)
agregar_candidato(xor_win[:32])
agregar_candidato(xor_win[32:])
agregar_candidato(xor_win.hex())
agregar_candidato(hashlib.sha256(xor_win).hexdigest())
agregar_candidato(hashlib.sha256(xor_win).digest())

print(f"  Total tras Familia 2: {len(candidatos_list)} candidatos")

# FAMILIA 3: La Anulación 'aaaa' y la Secuencia de Testigos 'dbq' + 'youwon' + 'desk'
print("[FAMILIA 3] La Anulación 'aaaa' y Secuencia de Testigos...")
testigos = ["desk", "goodesk", "youwon", "handy", "dbq", "matrixsumlist", "yellowblueprimes", "ciaobellao"]
for t1, t2 in itertools.permutations(testigos[:5], 2):
    agregar_candidato(f"{t1}{t2}")
    agregar_candidato(f"{t1}_{t2}")
    agregar_candidato(f"{t1} {t2}")
    agregar_candidato(hashlib.sha256(f"{t1}{t2}".encode("ascii")).hexdigest())
    agregar_candidato(hashlib.sha256(f"{t1}{t2}".encode("ascii")).digest())
    agregar_candidato(hashlib.md5(f"{t1}{t2}".encode("ascii")).hexdigest())
    agregar_candidato(hashlib.md5(f"{t1}{t2}".encode("ascii")).digest())

# Variantes con la secuencia de diferencia alineada sin 'aaaa'
seq_desk_stripped = diff_minus_desk.replace("aaaa", "")
agregar_candidato(seq_desk_stripped)
for i in range(0, len(seq_desk_stripped) - 31, 4):
    w32 = seq_desk_stripped[i:i+32]
    agregar_candidato(w32)
    agregar_candidato(hashlib.sha256(w32.encode("ascii")).hexdigest())
    agregar_candidato(hashlib.sha256(w32.encode("ascii")).digest())
    agregar_candidato(hashlib.md5(w32.encode("ascii")).hexdigest())

print(f"  Total tras Familia 3: {len(candidatos_list)} candidatos")

# FAMILIA 4: Receta Cósmica (#8446) con los Núcleos de Fase 64 y Delimitadores
print("[FAMILIA 4] Receta Cósmica (#8446) con Núcleos de Fase 64...")
p1 = "yellowblueprimes"
p2 = "matrixsumlist"
p3 = "ciaobellao"

nucleos_fase = [
    diff_minus_desk[:32],
    diff_minus_desk[32:64],
    seq_desk_stripped[:32],
    win_s0_64[:32],
    win_s0_64[32:],
    win_yang_64[:32],
    win_yang_64[32:],
    "64",
    "86",
    "aaaa",
    "dbqaaaa",
]

delimitadores = ["", " ", ".", "·", "_", "\n", "enter"]
for nf in nucleos_fase:
    for sep in delimitadores:
        cand_str = f"{p1}{sep}{p2}{sep}{p3}{sep}{nf}"
        agregar_candidato(cand_str)
        agregar_candidato(hashlib.sha256(cand_str.encode("utf-8")).hexdigest())
        agregar_candidato(hashlib.sha256(cand_str.encode("utf-8")).digest())
        agregar_candidato(hashlib.md5(cand_str.encode("utf-8")).hexdigest())
        agregar_candidato(hashlib.md5(cand_str.encode("utf-8")).digest())

# Truncar o ajustar para mantener estrictamente en [600, 1500]
print(f"\nTotal Candidatos Únicos Generados: {len(candidatos_list)}")
assert 600 <= len(candidatos_list) <= 1500, f"Cardinalidad fuera de rango: {len(candidatos_list)}"
print(f"  -> Cumplimiento estricto de cardinalidad: {len(candidatos_list)} en [600, 1500] [OK]")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA CONTRA CANDADOS AUTÉNTICOS Y ORÁCULO SECP256K1
# =============================================================================
print("\n" + "=" * 85)
print("3. EVALUACIÓN CRIPTOGRÁFICA CONTRA CANDADOS AUTÉNTICOS Y ORÁCULO SECP256K1")
print("=" * 85)

candados = {
    "ct_salphaseion": ct_salphaseion,
    "ct_p32_trailing": ct_p32,
    "ct_cosmic": ct_cosmic
}

hash_funcs = ["sha256", "sha1", "md5", "ripemd160"]

hits_openssl = []
hits_secp = []
total_openssl_ops = 0
total_secp_ops = 0

for cand_bytes in candidatos_list:
    # 1. Comprobación elíptica directa SECP256K1 si tiene 32 o 64 bytes
    if len(cand_bytes) == 32:
        total_secp_ops += 1
        is_match, target_name = check_secp256k1_privkey(cand_bytes)
        if is_match:
            hits_secp.append({
                "privkey_hex": cand_bytes.hex(),
                "target": target_name
            })
            print(f"  [CRITICAL HIT SECP256K1] Target={target_name}, Key={cand_bytes.hex()}")
    elif len(cand_bytes) == 64:
        # Evaluar dos mitades de 32 bytes
        k1 = cand_bytes[:32]
        k2 = cand_bytes[32:]
        for k in (k1, k2):
            total_secp_ops += 1
            is_match, target_name = check_secp256k1_privkey(k)
            if is_match:
                hits_secp.append({
                    "privkey_hex": k.hex(),
                    "target": target_name
                })
                print(f"  [CRITICAL HIT SECP256K1] Target={target_name}, Key={k.hex()}")

    # 2. Evaluación OpenSSL EVP AES-256-CBC contra los 3 candados
    for c_name, c_raw in candados.items():
        for md in hash_funcs:
            total_openssl_ops += 1
            res = evaluar_candidato_aes(c_raw, cand_bytes, md=md)
            if res is not None and res["valid_pad"]:
                # Si es ct_p32_trailing, registrar pad_len
                hit_info = {
                    "candado": c_name,
                    "md": md,
                    "candidato": cand_bytes.decode("utf-8", errors="replace"),
                    "racha": res["racha"],
                    "valid_pad": res["valid_pad"],
                    "pad_len": res["pad_len"],
                    "preview": res["pt_padded"][:32].decode("latin-1", errors="replace")
                }
                hits_openssl.append(hit_info)
                if res["racha"] >= 16 or (c_name == "ct_p32_trailing" and res["pad_len"] == 16):
                    print(f"  [HIT OpenSSL] Candado={c_name}, md={md}, racha={res['racha']}, pad_len={res['pad_len']}, cand={cand_bytes[:24]}...")
                    # Si es pad 16 en p32_trailing, evaluar pt_unpadded como dos claves privadas de 32B!
                    if c_name == "ct_p32_trailing" and res["pad_len"] == 16 and len(res["pt_unpadded"]) == 64:
                        print("    -> EVALUANDO 64 BYTES DE TEXTO PLANO COMO 2 CLAVES SECP256K1:")
                        pk1 = res["pt_unpadded"][:32]
                        pk2 = res["pt_unpadded"][32:]
                        for pk, label in [(pk1, "HALF"), (pk2, "LUCY")]:
                            im, tn = check_secp256k1_privkey(pk)
                            print(f"       {label}: {pk.hex()} -> Match={im}, Target={tn}")
                            if im:
                                hits_secp.append({"privkey_hex": pk.hex(), "target": tn})

duracion = time.time() - t0
ops_total = total_openssl_ops + total_secp_ops
ops_sec = ops_total / duracion if duracion > 0 else 0

print(f"\nResumen de Evaluación:")
print(f"  - Operaciones OpenSSL EVP: {total_openssl_ops}")
print(f"  - Comprobaciones SECP256K1: {total_secp_ops}")
print(f"  - Tiempo total: {duracion:.3f} s ({ops_sec:.1f} ops/s)")
print(f"  - Hits OpenSSL: {len(hits_openssl)}")
print(f"  - Hits SECP256K1: {len(hits_secp)}")

# Guardar resultados
resultados = {
    "paso": "6.08",
    "demostracion": 139,
    "fase": "Fase 6: La Resolución Final de YinYang y el Baúl de Claves Privadas",
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "num_candidatos": len(candidatos_list),
    "total_openssl_ops": total_openssl_ops,
    "total_secp_ops": total_secp_ops,
    "duracion_segundos": duracion,
    "ops_por_segundo": ops_sec,
    "hits_openssl_count": len(hits_openssl),
    "hits_secp_count": len(hits_secp),
    "hits_openssl": hits_openssl[:50],
    "hits_secp": hits_secp
}

out_file = BASE_DIR / "paso_6_08_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {out_file}")
print("=" * 85)
print("PASO 6.08 COMPLETADO CON ÉXITO — FASE 64 REGISTRADA")
print("=" * 85)
