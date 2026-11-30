"""
Exp 690: El Rectángulo Maestro de Beaufort 6x8 (48 Caracteres = 32 Bytes):
Lectura Fila por Fila, Columna por Columna, Espiral y Desbloqueo del Bloque 1 de salph_inner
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

# 2. Las 6 filas del Rectángulo Beaufort 6x8
grid_rows = [
    "CPKWGBNA",  # Fila 2
    "GJGDUNNV",  # Fila 3
    "PABTAFPA",  # Fila 4
    "AXMJYLZB",  # Fila 5
    "AUWERDNX",  # Fila 6
    "GAYDESKU",  # Fila 7
]

# Lectura fila por fila (48 chars)
read_rowwise = "".join(grid_rows)
# Lectura fila por fila inversa
read_rowwise_rev = read_rowwise[::-1]

# Lectura columna por columna (48 chars)
cols = []
for c in range(8):
    cols.append("".join(grid_rows[r][c] for r in range(6)))
read_colwise = "".join(cols)
read_colwise_rev = read_colwise[::-1]

# Lectura zigzag / serpiente (boustrophedon)
snake = []
for r in range(6):
    if r % 2 == 0:
        snake.append(grid_rows[r])
    else:
        snake.append(grid_rows[r][::-1])
read_snake = "".join(snake)

candidatos = [
    ("b6x8_rowwise_48", read_rowwise),
    ("b6x8_rowwise_rev_48", read_rowwise_rev),
    ("b6x8_colwise_48", read_colwise),
    ("b6x8_colwise_rev_48", read_colwise_rev),
    ("b6x8_snake_48", read_snake),
]

# Las 6 filas individuales (8 chars cada una)
for i, r_str in enumerate(grid_rows):
    candidatos.append((f"b6x8_row_{i+2}", r_str))

# Las 8 columnas individuales (6 chars cada una)
for i, c_str in enumerate(cols):
    candidatos.append((f"b6x8_col_{i+6}", c_str))

# 3. ¿Y si los 48 caracteres son tratados como Base64 o Hexadecimal?
# Intento de decodificación Base64 de read_rowwise y read_colwise (48 caracteres Base64 = exactamente 36 bytes)
for name, s in [("rowwise", read_rowwise), ("colwise", read_colwise)]:
    try:
        b64_raw = base64.b64decode(s)
        if len(b64_raw) == 36:
            candidatos.append((f"b6x8_{name}_as_b64_first32", b64_raw[:32]))
            candidatos.append((f"b6x8_{name}_as_b64_last32", b64_raw[4:]))
    except Exception:
        pass

# Hashes SHA-256 de todas las combinaciones generadas
for name, val in list(candidatos):
    if isinstance(val, str):
        candidatos.append((f"sha256_{name}", hashlib.sha256(val.encode("ascii")).hexdigest()))
    elif isinstance(val, bytes):
        candidatos.append((f"sha256_{name}", hashlib.sha256(val).hexdigest()))

print(f"Total candidatos evaluados en Exp 690: {len(candidatos)}")

# 4. Evaluación en oráculos AES y SECP256k1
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

    # Comprobación SECP256k1 para cualquier candidato de 32 bytes o 64 hex
    if isinstance(cand, str) and len(cand) == 64:
        try:
            val_bytes = bytes.fromhex(cand)
            secp_checks += 1
            is_match, wallet_id = check_secp256k1_privkey(val_bytes)
            if is_match:
                print(f"!!! HIT SECP256K1 ENCONTRADO !!!: {desc} -> {wallet_id}")
                hits.append(("SECP256K1", desc, wallet_id))
        except ValueError:
            pass
    elif isinstance(cand, bytes) and len(cand) == 32:
        secp_checks += 1
        is_match, wallet_id = check_secp256k1_privkey(cand)
        if is_match:
            print(f"!!! HIT SECP256K1 ENCONTRADO !!!: {desc} -> {wallet_id}")
            hits.append(("SECP256K1", desc, wallet_id))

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

print(f"\nResultados Exp 690:")
print(f"Operaciones AES evaluadas: {ops_aes}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad encontrados: {len(hits)}")
