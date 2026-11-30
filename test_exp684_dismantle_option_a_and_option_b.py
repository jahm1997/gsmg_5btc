"""
Exp 684: Desmantelamiento Total - Validacion Exhaustiva de Opcion A (Cola 64 Chars) y Opcion B (Matriz 7x7)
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
s0 = "VOZIJBDTIQBRGVEOMZNBCYOUWONXCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# 1. Controles positivos
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p2, h_p2, md="sha256")["racha"] >= 600

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p32, h_p32, md="sha256")["racha"] >= 400
print("Controles Fase 2 y Fase 3.2: PASS 100%")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()

secp_checks = []
candidatos_aes = []

# ==============================================================================
# SECCIÓN 1: VALIDACIÓN EXHAUSTIVA DE OPCIÓN A (COLA DE 64 CARACTERES)
# ==============================================================================
print("\n--- [OPCIÓN A] Desmantelando la Cola de 64 Caracteres ---")
tail64 = s0[27:]
assert len(tail64) == 64

# Bipartición en 2 mitades de 32 caracteres (Half y BetterHalf)
h1_32 = tail64[:32]
h2_32 = tail64[32:]
print("H1 (32 chars):", h1_32)
print("H2 (32 chars):", h2_32)

# Probar H1 y H2 directamente como escalares secp256k1 (ASCII bytes)
secp_checks.append(("opA_h1_raw", h1_32.encode("ascii")))
secp_checks.append(("opA_h2_raw", h2_32.encode("ascii")))
secp_checks.append(("opA_h1_rev", h1_32[::-1].encode("ascii")))
secp_checks.append(("opA_h2_rev", h2_32[::-1].encode("ascii")))

# H1 y H2 como claves AES
candidatos_aes.append(("opA_h1_32", h1_32))
candidatos_aes.append(("opA_h2_32", h2_32))
candidatos_aes.append(("opA_tail64", tail64))
candidatos_aes.append(("opA_tail64_rev", tail64[::-1]))

# Cola sin 'X' (59 caracteres) dividida en 5 palabras simétricas:
# W1 (8), W2 (19), W3 (12), W4 (8), W5 (12)
w1 = "CPKWGBNA"
w2 = "DGJGDUNNVMPABTAFPAA"
w3 = "MJYLZBUWERDN"
w4 = "YDESKUOB"
w5 = "CAMVDJLQTSGA"

# Combinaciones de pares simétricos:
# Par de 8 letras: W1 + W4 (16 chars = 1 bloque AES)
pair_8_8 = w1 + w4
pair_8_8_rev = w4 + w1
candidatos_aes.append(("opA_pair_8_8", pair_8_8))
candidatos_aes.append(("opA_pair_8_8_rev", pair_8_8_rev))

# Par de 12 letras: W3 + W5 (24 chars)
pair_12_12 = w3 + w5
pair_12_12_rev = w5 + w3
candidatos_aes.append(("opA_pair_12_12", pair_12_12))
candidatos_aes.append(("opA_pair_12_12_rev", pair_12_12_rev))

# Par simétrico completo de 8+12 y 12+8:
# (W1 + W3) = 8 + 12 = 20 chars
# (W4 + W5) = 8 + 12 = 20 chars
candidatos_aes.append(("opA_w1_w3", w1 + w3))
candidatos_aes.append(("opA_w4_w5", w4 + w5))
candidatos_aes.append(("opA_w1_w4_w3_w5", w1 + w4 + w3 + w5))

# Toda la cadena de 59 letras sin X
clean59 = w1 + w2 + w3 + w4 + w5
candidatos_aes.append(("opA_clean59", clean59))
candidatos_aes.append(("opA_clean59_sha256", hashlib.sha256(clean59.encode("ascii")).hexdigest()))

# ==============================================================================
# SECCIÓN 2: VALIDACIÓN EXHAUSTIVA DE OPCIÓN B (MATRIZ 7x7 DE DBBI - 49 CARACTERES)
# ==============================================================================
print("\n--- [OPCIÓN B] Desmantelando la Matriz Cuadrada 7x7 (49 Letras) ---")
p0 = dbbi[:49]
grid7 = [list(p0[r*7:(r+1)*7]) for r in range(7)]

# 1. Lectura por columnas (Transpuesta directa)
p0_cols = "".join("".join(grid7[r][c] for r in range(7)) for c in range(7))
candidatos_aes.append(("opB_p0_cols", p0_cols))

# 2. Lectura en Boustrophedon (serpiente: izq->der, der->izq)
snake = []
for r in range(7):
    row_chars = grid7[r]
    if r % 2 == 1:
        snake.extend(row_chars[::-1])
    else:
        snake.extend(row_chars)
p0_snake = "".join(snake)
candidatos_aes.append(("opB_p0_snake", p0_snake))

# 3. Lectura de Diagonales principales y secundarias
# 7 diagonales principales mod 7
diag_slices = []
for d in range(7):
    diag_slices.append("".join(grid7[r][(r+d)%7] for r in range(7)))
p0_diags = "".join(diag_slices)
candidatos_aes.append(("opB_p0_diags", p0_diags))

# 4. Extracción de las esquinas y bordes vs centro 5x5 vs centro 3x3
border_chars = []
for c in range(7): border_chars.append(grid7[0][c])
for r in range(1, 6): border_chars.append(grid7[r][6])
for c in range(6, -1, -1): border_chars.append(grid7[6][c])
for r in range(5, 0, -1): border_chars.append(grid7[r][0])
border24 = "".join(border_chars)  # 24 caracteres en el perímetro exterior (pi(91)=24!)
print(f"Perímetro exterior 7x7: {len(border24)} caracteres (¡Exactamente 24!)")
candidatos_aes.append(("opB_p0_border24", border24))

# Centro interior 5x5 (25 caracteres = 5x5 Polybius!)
inner25_chars = []
for r in range(1, 6):
    for c in range(1, 6):
        inner25_chars.append(grid7[r][c])
inner25 = "".join(inner25_chars)
print(f"Núcleo interior 5x5: {len(inner25)} caracteres (¡Exactamente 25!)")
candidatos_aes.append(("opB_p0_inner25", inner25))

# Centro exacto 3x3 (9 caracteres)
inner9_chars = []
for r in range(2, 5):
    for c in range(2, 5):
        inner9_chars.append(grid7[r][c])
inner9 = "".join(inner9_chars)
print(f"Centro exacto 3x3: {len(inner9)} caracteres (¡Exactamente 9!)")
candidatos_aes.append(("opB_p0_inner9", inner9))

# 5. Acoplamiento de p0 (49 chars) con p1 (39 chars) sin la bisagra bef:
p1 = dbbi[52:]
assert len(p1) == 39
# 49 + 39 = 88 caracteres (88 chars = múltiplo de 8 = 11 bytes en base-9!)
p88 = p0 + p1
candidatos_aes.append(("opB_p88_no_bef", p88))
candidatos_aes.append(("opB_p88_sha256", hashlib.sha256(p88.encode("ascii")).hexdigest()))

# ==============================================================================
# EVALUACIÓN DE CANDIDATOS SECP256K1
# ==============================================================================
print(f"\n--- Evaluando {len(secp_checks)} Candidatos SECP256K1 ---")
secp_hits = []
for name, kbytes in secp_checks:
    res = check_secp256k1_privkey(kbytes)
    if res[0]:
        secp_hits.append((name, res))
        print("🎉 ¡HIT SECP256K1!:", name, res)
print(f"Total Hits SECP256K1: {len(secp_hits)}")

# ==============================================================================
# EVALUACIÓN AES SOBRE CANDADOS REALES
# ==============================================================================
print(f"\n--- Evaluando {len(candidatos_aes)} Candidatos AES Base ---")
ops = 0
aes_hits = []
for desc, cand in candidatos_aes:
    cand_bytes = cand.encode("utf-8") if isinstance(cand, str) else cand
    forms = [
        ("raw", cand_bytes),
        ("sha256_hex", hashlib.sha256(cand_bytes).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(cand_bytes).digest()),
        ("md5_hex", hashlib.md5(cand_bytes).hexdigest().encode("ascii")),
    ]
    for fname, fbytes in forms:
        for md in ["sha256", "md5"]:
            ops += 2
            r1 = evaluar_candidato_aes(ct_trail, fbytes, md=md)
            if r1 is not None and (r1.get("tipo") in ("ascii", "hex64", "wif") or r1.get("racha", 0) > 40):
                aes_hits.append((desc, fname, md, "trailing", r1))
            r2 = evaluar_candidato_aes(ct_salph, fbytes, md=md)
            if r2 is not None and (r2.get("tipo") in ("ascii", "hex64", "wif") or r2.get("racha", 0) > 40):
                aes_hits.append((desc, fname, md, "salphaseion", r2))

print(f"Total operaciones AES evaluadas: {ops}")
print(f"Total Hits AES encontrados: {len(aes_hits)}")
for h in aes_hits:
    print("AES HIT:", h)
