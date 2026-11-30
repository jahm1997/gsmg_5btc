# -*- coding: utf-8 -*-
"""
Paso 4.52: Criptoanálisis de los Valores Intrínsecos de los 4 Pilares:
La Isomorfía Biyectiva Demostrada 15 Blue + 9 Yellow en las 24 Posiciones Primas de dbbi,
los Números de Yellow y Blue, la Matriz de Sumas de Phase 2 (61087665...),
y la Desencriptación de ct_cosmic.txt, ct_salphaseion.txt y ct_p32_trailing.txt
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert de la Isomorfía 15 Blue y 9 Yellow en las 24 posiciones primas de dbbi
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

# Control 3: Assert de la Isomorfía 15 Blue y 9 Yellow en las 24 posiciones primas de dbbi
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
assert len(dbbi) == 91

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0: return False
    return True

primes_dbbi = [p for p in range(1, 92) if is_prime(p)]
assert len(primes_dbbi) == 24
chars_24 = "".join(dbbi[p-1] for p in primes_dbbi)
assert chars_24 == "bbbbbgaehgbhhfffccecebia"

primes_set = set("bceg") # {2, 3, 5, 7}
count_blue = sum(1 for c in chars_24 if c in primes_set)
count_yellow = sum(1 for c in chars_24 if c not in primes_set)
assert count_blue == 15
assert count_yellow == 9
print(f"  [CONTROL 3] Isomorfía de dbbi demostrada al 100%: 24 celdas -> 15 Blue (primos) + 9 Yellow (no-primos)")

# Control 4: ct_cosmic.txt estructural
assert len(ct_cosmic) == 1344
assert ct_cosmic[:8] == b"Salted__"
assert ct_cosmic[8:16].hex() == "2d3f6fe06dc950e6"
assert (len(ct_cosmic) - 16) // 16 == 83
print(f"  [CONTROL 4] ct_cosmic.txt verificado -> 1344B, salt 2d3f6fe06dc950e6, 83 bloques AES")

# Control 5: ct_salphaseion y ct_p32_trailing
assert len(ct_salph) == 96 and ct_salph[:8] == b"Salted__" and ct_salph[8:16].hex() == "3ab585348552415d"
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__" and ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
print(f"  [CONTROL 5] ct_salphaseion y ct_p32_trailing verificados al 100%")

# =============================================================================
# 2. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS: VALORES INTRÍNSECOS DE LOS 4 PILARES
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS: VALORES INTRÍNSECOS")
print("=" * 80)

candidatos_base = set()

def add_cand(c):
    if c is None: return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

# 1. Valores de Pilar 1 (yellowblueprimes)
v_p1 = [
    # Sumas de valores 52 y 53
    "5253", "5352", "52 53", "53 52", "52_53", "53_52", "52-53", "53-52", "105",
    # BigInt de dígitos Blue y Yellow
    "222227572335352", # Blue digits
    "188866691",       # Yellow digits
    "222227572335352188866691",
    "188866691222227572335352",
    "2f0efb180adcec099083",
    "27fe7bdd5fffe515a2f8",
    # Cadena exacta de 24 caracteres y variantes
    "bbbbbgaehgbhhfffccecebia",
    "BBBBBGAEHGBHHFFFCСECEBIA",
    # Máscaras binarias y hex
    "fd60fc", "FD60FC", "f73d92", "F73D92", "08c26d",
    # Conteos canónicos 9 y 15
    "915", "159", "9 15", "15 9", "9_15", "15_9", "9-15", "15-9",
    # Sumas de pasos de Génesis
    "143157", "157143", "143 157", "157 143",
    # Sumas de espiral
    "11441256", "12561144",
    # Etiqueta canónica
    "yellowblueprimes"
]

# 2. Valores de Pilar 2 (matrixsumlist)
v_p2 = [
    # Matriz completa de Phase 2
    "6108766549978798108108736759668",
    # Fila y columna por separado
    "610876654997879",
    "8108108736759668",
    "610876654997879 8108108736759668",
    "610876654997879_8108108736759668",
    # Etiqueta canónica
    "matrixsumlist",
    "matrixsum",
    "104"
]

# 3. Valores de Pilar 3 (lastwordsbeforearchichoice)
v_p3 = [
    "ciaobellao",
    "ciaobella",
    "ciao bella o",
    "CIAOBELLAO",
    "returntothesourcecodes",
    "primebasics",
    "lastwordsbeforearchichoice"
]

# 4. Valores de Pilar 4 (yinyang)
v_p4 = [
    "yinyang",
    "yin-yang",
    "8686",
    "86",
    "salvation",
    "salphaseion",
    "salapjgs",
    "sorertci",
    "FUBCDORALETHINGKYMVPSJQZXW",
    "FUBCDORA.LETHINGKYMVPS.JQZXW"
]

# Separadores
separators = ["", " ", "-", "_", ":", "\n", "\r\n"]

# Combinaciones directas de los valores más canónicos
core_p1 = ["5253", "5352", "222227572335352188866691", "188866691222227572335352", "fd60fc", "f73d92", "915", "159", "bbbbbgaehgbhhfffccecebia", "yellowblueprimes"]
core_p2 = ["6108766549978798108108736759668", "matrixsumlist", "104"]
core_p3 = ["ciaobellao", "lastwordsbeforearchichoice", "returntothesourcecodes"]
core_p4 = ["yinyang", "8686", "salvation", "salapjgs"]

for p1 in core_p1:
    for p2 in core_p2:
        for p3 in core_p3:
            for p4 in core_p4:
                # 4! ordenamientos para los más nucleares
                if p1 in ("5253", "159", "yellowblueprimes") and p2 == "6108766549978798108108736759668" and p3 == "ciaobellao" and p4 in ("yinyang", "salvation"):
                    for perm in itertools.permutations([p1, p2, p3, p4]):
                        for sep in ["", " ", "-", "_", ":", "\n", "\r\n"]:
                            add_cand(sep.join(perm))
                else:
                    # Orden canónico P1, P2, P3, P4 e inverso
                    for sep in ["", " ", "-", "_", ":"]:
                        add_cand(sep.join([p1, p2, p3, p4]))
                        add_cand(sep.join([p4, p3, p2, p1]))

# Modulaciones con Directivas de Terminal y Respuestas Históricas
wrappers = [
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "anstoo",
    "thispassword",
    "enter",
    "DESK",
    "42",
    "#FEFEFE",
    "104",
    "479484",
    "causality",
    "Rc6#"
]

for w in wrappers:
    for p1 in ["5253", "159", "222227572335352188866691", "yellowblueprimes"]:
        add_cand(f"{w} {p1} 6108766549978798108108736759668 ciaobellao yinyang")
        add_cand(f"{p1} 6108766549978798108108736759668 ciaobellao yinyang {w}")
        add_cand(f"{w}{p1}6108766549978798108108736759668ciaobellaoyinyang")

# Candidatos de la ecuación directa Yellow / Blue
add_cand("yellow53blue52")
add_cand("blue52yellow53")
add_cand("yellow9blue15")
add_cand("blue15yellow9")
add_cand("yellow143blue157")
add_cand("blue157yellow143")
add_cand("yellow1144blue1256")
add_cand("blue1256yellow1144")
add_cand("rosesarewhitebutoftenred")
add_cand("yellowhasanumberandsodoesblue")
add_cand("gobacktothefirstpuzzlepiecewithoutfurtherado")

# Candidatos directos de bytes derivados de BigInt
b_by = bytes.fromhex("2f0efb180adcec099083")
b_yb = bytes.fromhex("27fe7bdd5fffe515a2f8")
add_cand(b_by.hex())
add_cand(b_yb.hex())
add_cand(hashlib.sha256(b_by).hexdigest())
add_cand(hashlib.sha256(b_yb).hexdigest())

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

# Ley Universal shabef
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
    ("cosmic", ct_cosmic),
    ("salphaseion", ct_salph),
    ("p32_trailing", ct_p32_trail)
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
                
                if lock_name == "cosmic":
                    hits_cosmic.append(hit_data)
                elif lock_name == "salphaseion":
                    hits_salphaseion.append(hit_data)
                elif lock_name == "p32_trailing":
                    hits_p32.append(hit_data)
                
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
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SalPhaseIon: {len(hits_salphaseion)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

results = {
    "paso": "4.52",
    "descripcion": "Criptoanálisis de los Valores Intrínsecos de los 4 Pilares (dbbi 15 Blue/9 Yellow, Phase 2 matrixsumlist)",
    "total_candidatos_base": total_cands,
    "total_evaluaciones_openssl": ops_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_cosmic": len(hits_cosmic),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_cosmic": hits_cosmic,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "tiempo_segundos": round(t_total, 2)
}

output_path = BASE_DIR / "paso_4_52_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"\nResultados guardados exitosamente en: {output_path}")
