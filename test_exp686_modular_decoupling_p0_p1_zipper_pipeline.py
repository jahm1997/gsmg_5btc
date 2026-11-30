"""
Exp 686: Desacoplamiento Modular de P0 (49) y P1 (39), Cremallera Zipper (24 <-> 25) y Pipeline salph_inner
"""
import base64
import hashlib
import json
from pathlib import Path
from gsmg_oracle import (
    evaluar_candidato_aes,
    check_secp256k1_privkey,
    openssl_kdf,
    decrypt_aes_cbc,
    unpad_pkcs7,
    racha_imprimible,
    HASH160_HALF,
    HASH160_LUCY,
)

BASE_DIR = Path("puzzles/gsmg_5btc")
with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    soup = json.load(f)

dbbi = soup["dbbi"]
faed = soup["faed"]

# 1. Controles positivos obligatorios
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p2, h_p2, md="sha256")["racha"] >= 600

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p32, h_p32, md="sha256")["racha"] >= 400
print("Controles Fase 2 y Fase 3.2: PASS 100%")

# Target ciphertexts
ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()

# salph_inner Block 1 (primeros 48 bytes base64 = 8 bytes Salted__ + 8 bytes Salt + 32 bytes ciphertext = 2 bloques AES)
line1_b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
block1_bytes = base64.b64decode(line1_b64)

# 2. Descomposición geométrica de dbbi
p0 = dbbi[:49]
sep = dbbi[49:52] # 'bef'
p1 = dbbi[52:]    # 39 chars

grid7 = [list(p0[r*7:(r+1)*7]) for r in range(7)]

# Perímetro 24
border_chars = []
for c in range(7): border_chars.append(grid7[0][c])
for r in range(1, 6): border_chars.append(grid7[r][6])
for c in range(6, -1, -1): border_chars.append(grid7[6][c])
for r in range(5, 0, -1): border_chars.append(grid7[r][0])
border24 = "".join(border_chars)

# Núcleo 25
inner25_chars = []
for r in range(1, 6):
    for c in range(1, 6):
        inner25_chars.append(grid7[r][c])
inner25 = "".join(inner25_chars)

# Centro 9
inner9_chars = []
for r in range(2, 5):
    for c in range(2, 5):
        inner9_chars.append(grid7[r][c])
inner9 = "".join(inner9_chars)

# 3. Formulación de Candidatos
candidatos = []

# A. Cremallera (Zipper) entre border24 e inner25
# Opción 1: inner25 primero (len 25) intercalado con border24 (len 24) -> 49 chars
zip1 = []
for i in range(24):
    zip1.append(inner25[i])
    zip1.append(border24[i])
zip1.append(inner25[24])
zipper_str1 = "".join(zip1)
candidatos.append(("zipper_inner_border", zipper_str1))

# Opción 2: border24 primero intercalado con inner25 -> 49 chars
zip2 = []
for i in range(24):
    zip2.append(border24[i])
    zip2.append(inner25[i])
zip2.append(inner25[24])
zipper_str2 = "".join(zip2)
candidatos.append(("zipper_border_inner", zipper_str2))

# B. Desacoplamiento Modular de P1 (39 chars) con border24 (24 chars)
def a2i(c): return ord(c.lower()) - ord('a')
def i2a(n): return chr(ord('a') + (n % 26))
def i2base9(n): return chr(ord('a') + (n % 9))

# Vigenère mod 26: (p1[i] - border24[i%24]) mod 26
p1_vig26 = "".join(i2a(a2i(p1[i]) - a2i(border24[i % 24])) for i in range(39))
candidatos.append(("p1_vig26_by_border24", p1_vig26))

# Beaufort mod 26: (border24[i%24] - p1[i]) mod 26
p1_beau26 = "".join(i2a(a2i(border24[i % 24]) - a2i(p1[i])) for i in range(39))
candidatos.append(("p1_beau26_by_border24", p1_beau26))

# Vigenère mod 9 (alfabeto nativo a..i = 0..8)
p1_vig9 = "".join(i2base9(a2i(p1[i]) - a2i(border24[i % 24])) for i in range(39))
candidatos.append(("p1_vig9_by_border24", p1_vig9))

# Beaufort mod 9
p1_beau9 = "".join(i2base9(a2i(border24[i % 24]) - a2i(p1[i])) for i in range(39))
candidatos.append(("p1_beau9_by_border24", p1_beau9))

# C. Desacoplamiento Modular de P1 (39 chars) con inner25 (25 chars)
p1_vig26_in = "".join(i2a(a2i(p1[i]) - a2i(inner25[i % 25])) for i in range(39))
candidatos.append(("p1_vig26_by_inner25", p1_vig26_in))

p1_beau26_in = "".join(i2a(a2i(inner25[i % 25]) - a2i(p1[i])) for i in range(39))
candidatos.append(("p1_beau26_by_inner25", p1_beau26_in))

p1_vig9_in = "".join(i2base9(a2i(p1[i]) - a2i(inner25[i % 25])) for i in range(39))
candidatos.append(("p1_vig9_by_inner25", p1_vig9_in))

p1_beau9_in = "".join(i2base9(a2i(inner25[i % 25]) - a2i(p1[i])) for i in range(39))
candidatos.append(("p1_beau9_by_inner25", p1_beau9_in))

# D. Cruce de Filas de P1 (3x13) contra las filas con 'NAMEFGHI' de M91 (filas 4, 5, 6)
m91_r4 = "dopsbnamefghi"
m91_r5 = "optcbnamefghi"
m91_r6 = "rtcdbnamefghi"
m91_3rows = m91_r4 + m91_r5 + m91_r6 # 39 chars

p1_vig26_m91 = "".join(i2a(a2i(p1[i]) - a2i(m91_3rows[i])) for i in range(39))
candidatos.append(("p1_vig26_by_m91_3rows", p1_vig26_m91))

p1_beau26_m91 = "".join(i2a(a2i(m91_3rows[i]) - a2i(p1[i])) for i in range(39))
candidatos.append(("p1_beau26_by_m91_3rows", p1_beau26_m91))

# E. Reemplazo / Fusión de 'bef' (256)
# P0 + '256' + P1
p0_256_p1 = f"{p0}256{p1}"
candidatos.append(("p0_256_p1", p0_256_p1))

# P0 + 'sha256' + P1
p0_sha256_p1 = f"{p0}sha256{p1}"
candidatos.append(("p0_sha256_p1", p0_sha256_p1))

# Solo P1 en claro
candidatos.append(("p1_raw", p1))

# Solo P0 en claro
candidatos.append(("p0_raw", p0))

# F. SHA-256 de las combinaciones clave
for name, val in list(candidatos):
    h = hashlib.sha256(val.encode("ascii")).hexdigest()
    candidatos.append((f"sha256_{name}", h))

print(f"Total candidatos generados en Exp 686: {len(candidatos)}")

# 4. Evaluación en Oráculo AES y SECP256k1
ops_aes = 0
secp_checks = 0
hits = []

targets = [
    ("trailing_96B", ct_trail),
    ("salph_full_96B", ct_salph),
    ("salph_block1_48B", block1_bytes),
]

for desc, cand in candidatos:
    cand_bytes = cand.encode("utf-8") if isinstance(cand, str) else cand
    forms = [
        ("raw", cand_bytes),
        ("sha256_hex", hashlib.sha256(cand_bytes).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(cand_bytes).digest()),
    ]
    
    # Comprobar si el candidato es un escalar SECP256k1 válido de 32 bytes / 64 hex
    if len(cand) == 64:
        try:
            val_bytes = bytes.fromhex(cand)
            secp_checks += 1
            is_match, wallet_id = check_secp256k1_privkey(val_bytes)
            if is_match:
                print(f"!!! HIT SECP256K1 ENCONTRADO !!!: {desc} -> {wallet_id}")
                hits.append(("SECP256K1", desc, wallet_id))
        except ValueError:
            pass

    for fname, fbytes in forms:
        for md in ["sha256", "md5"]:
            for tname, ct in targets:
                ops_aes += 1
                r = evaluar_candidato_aes(ct, fbytes, md=md)
                if r is not None and (r.get("tipo") in ("ascii", "hex64", "wif") or r.get("racha", 0) > 40):
                    hits.append((desc, fname, md, tname, r))
                    print(f"!!! HIT AES ENCONTRADO !!!: {desc} ({fname}, md={md}, target={tname}) -> {r}")

print(f"\nResultados Exp 686:")
print(f"Operaciones AES evaluadas: {ops_aes}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad: {len(hits)}")
