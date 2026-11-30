"""
Exp 687: Análisis Criptográfico de los 5 Segmentos de Tail64 (8-19-12-8-12) y Acoplamiento P1 con NAMEFGHI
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

# 1. Controles positivos obligatorios
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p2, h_p2, md="sha256")["racha"] >= 600

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p32, h_p32, md="sha256")["racha"] >= 400
print("Controles Fase 2 y Fase 3.2: PASS 100%")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()
line1_b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
block1_bytes = base64.b64decode(line1_b64)

# 2. Los 5 Segmentos de tail64
tail64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
seg0 = "CPKWGBNA"             # 8 chars
seg1 = "DGJGDUNNVMPABTAFPAA"  # 19 chars
seg2 = "MJYLZBUWERDN"         # 12 chars
seg3 = "YDESKUOB"             # 8 chars (contiene DESK)
seg4 = "CAMVDJLQTSGA"         # 12 chars

# 3. Acoplamiento P1 con NAMEFGHI
# Rows 4, 5, 6 de dbbi (13 cols cada una)
dbbi_r4 = dbbi[4*13:5*13] # 'fcdbbfcccgbfb'
dbbi_r5 = dbbi[5*13:6*13] # 'eeggecbedcibf'
dbbi_r6 = dbbi[6*13:7*13] # 'bffgigbeeeabe'

# Sufijo de 8 caracteres que en M91 es 'NAMEFGHI'
namefghi = "NAMEFGHI"
r4_suf8 = dbbi_r4[5:13] # 'fcccgbfb'
r5_suf8 = dbbi_r5[5:13] # 'cbedcibf'
r6_suf8 = dbbi_r6[5:13] # 'gbeeeabe'

def a2i(c): return ord(c.upper()) - ord('A')
def i2a(n): return chr(ord('A') + (n % 26))

candidatos = []

# A. Descifrado Vigenère y Beaufort del sufijo NAMEFGHI contra las filas 4, 5, 6 de dbbi
for r_name, suf in [("r4", r4_suf8), ("r5", r5_suf8), ("r6", r6_suf8)]:
    vig = "".join(i2a(a2i(suf[i]) - a2i(namefghi[i])) for i in range(8))
    beau = "".join(i2a(a2i(namefghi[i]) - a2i(suf[i])) for i in range(8))
    candidatos.append((f"namefghi_vig_{r_name}", vig))
    candidatos.append((f"namefghi_beau_{r_name}", beau))

# Combinación de los 3 bloques de 8 chars (24 chars = 192 bits)
vig_24 = "".join(i2a(a2i(s[i]) - a2i(namefghi[i])) for s in [r4_suf8, r5_suf8, r6_suf8] for i in range(8))
beau_24 = "".join(i2a(a2i(namefghi[i]) - a2i(s[i])) for s in [r4_suf8, r5_suf8, r6_suf8] for i in range(8))
candidatos.append(("namefghi_vig_24", vig_24))
candidatos.append(("namefghi_beau_24", beau_24))

# B. Análisis de Segmentos de tail64
# Clave DESK aplicada sobre los segmentos
for idx, seg in [(0, seg0), (1, seg1), (2, seg2), (4, seg4)]:
    vig_desk = "".join(i2a(a2i(seg[i]) - a2i("DESK"[i % 4])) for i in range(len(seg)))
    beau_desk = "".join(i2a(a2i("DESK"[i % 4]) - a2i(seg[i])) for i in range(len(seg)))
    candidatos.append((f"seg{idx}_vig_desk", vig_desk))
    candidatos.append((f"seg{idx}_beau_desk", beau_desk))

# Clave YOUWON aplicada sobre los segmentos
for idx, seg in [(0, seg0), (1, seg1), (2, seg2), (3, seg3), (4, seg4)]:
    vig_yw = "".join(i2a(a2i(seg[i]) - a2i("YOUWON"[i % 6])) for i in range(len(seg)))
    beau_yw = "".join(i2a(a2i("YOUWON"[i % 6]) - a2i(seg[i])) for i in range(len(seg)))
    candidatos.append((f"seg{idx}_vig_youwon", vig_yw))
    candidatos.append((f"seg{idx}_beau_youwon", beau_yw))

# Reensamblado simétrico de pares:
# Par 8+8: seg0 + seg3 ("CPKWGBNA" + "YDESKUOB") = 16 chars
pair_8_8 = seg0 + seg3
pair_8_8_inv = seg3 + seg0
candidatos.append(("pair_8_8", pair_8_8))
candidatos.append(("pair_8_8_inv", pair_8_8_inv))

# Par 12+12: seg2 + seg4 ("MJYLZBUWERDN" + "CAMVDJLQTSGA") = 24 chars
pair_12_12 = seg2 + seg4
pair_12_12_inv = seg4 + seg2
candidatos.append(("pair_12_12", pair_12_12))
candidatos.append(("pair_12_12_inv", pair_12_12_inv))

# Fusión simétrica 16 + 24 + 19 = 59 chars (o 64 con X)
full_sym_59 = pair_8_8 + pair_12_12 + seg1
candidatos.append(("full_sym_59", full_sym_59))

# C. Formas criptográficas de tail64 directa
candidatos.append(("tail64_raw", tail64))
# tail64 sin las 'X' (59 chars)
tail59 = tail64.replace("X", "")
candidatos.append(("tail59_raw", tail59))

# Clave combinada: YOUWON + DESK
candidatos.append(("youwon_desk", "YOUWONDESK"))
candidatos.append(("youwon_desk_space", "YOUWON DESK"))
candidatos.append(("desk_youwon", "DESKYOUWON"))

# Hashes SHA-256 de todas las combinaciones generadas
for name, val in list(candidatos):
    h = hashlib.sha256(val.encode("ascii")).hexdigest()
    candidatos.append((f"sha256_{name}", h))

print(f"Total candidatos evaluados en Exp 687: {len(candidatos)}")

# 4. Evaluación exhaustiva en oráculo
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

    forms = [
        ("raw", cand_bytes),
        ("sha256_hex", hashlib.sha256(cand_bytes).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(cand_bytes).digest()),
    ]

    for fname, fbytes in forms:
        for md in ["sha256", "md5"]:
            for tname, ct in targets:
                ops_aes += 1
                r = evaluar_candidato_aes(ct, fbytes, md=md)
                if r is not None and (r.get("tipo") in ("ascii", "hex64", "wif") or r.get("racha", 0) > 40):
                    hits.append((desc, fname, md, tname, r))
                    print(f"!!! HIT AES ENCONTRADO !!!: {desc} ({fname}, md={md}, target={tname}) -> {r}")

print(f"\nResultados Exp 687:")
print(f"Operaciones AES evaluadas: {ops_aes}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad encontrados: {len(hits)}")
