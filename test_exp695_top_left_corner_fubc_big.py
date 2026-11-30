"""
Exp 695: Desmantelamiento del Rincón 1 (Superior Izquierdo 4x4): Diagonal FUBC, dbbi 'big' y Beaufort 'VOZ VEO'
"""
import base64
import hashlib
import json
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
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

# 2. Las 16 celdas del Rincón Superior Izquierdo 4x4
# Row 0: F I N C
# Row 1: d U G E
# Row 2: b b B S
# Row 3: b i g C
grid_rows = [
    "FINC",
    "dUGE",
    "bbBS",
    "bigC",
]

rowwise_16 = "".join(grid_rows)
colwise_16 = "".join("".join(grid_rows[r][c] for r in range(4)) for c in range(4))

# Cadenas emergentes
candidatos_pass = [
    ("corner1_rowwise_16", rowwise_16),
    ("corner1_colwise_16", colwise_16),
    ("corner1_rowwise_lower", rowwise_16.lower()),
    ("corner1_colwise_lower", colwise_16.lower()),
    ("corner1_diagonal_fubc", "FUBC"),
    ("corner1_diagonal_fubc_lower", "fubc"),
    ("corner1_beaufort_vozveo", "VOZVEO"),
    ("corner1_beaufort_voz_veo", "VOZ VEO"),
    ("corner1_beaufort_voz", "VOZ"),
    ("corner1_dbbi_big", "big"),
    ("corner1_dbbi_big_upper", "BIG"),
    ("corner1_dbb_big", "dbbbig"),
    ("corner1_dbb_big_space", "dbb big"),
    ("fubc_big", "FUBCBIG"),
    ("fubc_big_lower", "fubcbig"),
    ("fubc_vozveo", "FUBCVOZVEO"),
]

# 3. Direct AES CBC con el bloque de 16 bytes como IV / KEY
keys_32 = [
    ("sha256_rowwise_16", hashlib.sha256(rowwise_16.encode("ascii")).digest()),
    ("sha256_colwise_16", hashlib.sha256(colwise_16.encode("ascii")).digest()),
    ("sha256_fubc", hashlib.sha256(b"FUBC").digest()),
    ("sha256_vozveo", hashlib.sha256(b"VOZVEO").digest()),
    ("sha256_big", hashlib.sha256(b"BIG").digest()),
]

ivs_16 = [
    ("iv_rowwise_16", rowwise_16.encode("ascii")),
    ("iv_colwise_16", colwise_16.encode("ascii")),
    ("md5_fubc", hashlib.md5(b"FUBC").digest()),
    ("md5_vozveo", hashlib.md5(b"VOZVEO").digest()),
]

targets_payload = [
    ("trailing_payload", ct_trail[16:]),
    ("salph_payload", ct_salph[16:]),
    ("block1_payload", block1_bytes[16:]),
]

direct_hits = []
direct_ops = 0

for k_name, k_bytes in keys_32:
    for iv_name, iv_bytes in ivs_16:
        for t_name, p_bytes in targets_payload:
            direct_ops += 1
            try:
                cipher = Cipher(algorithms.AES(k_bytes), modes.CBC(iv_bytes))
                decryptor = cipher.decryptor()
                dec = decryptor.update(p_bytes) + decryptor.finalize()
                pad_len = dec[-1]
                if 1 <= pad_len <= 16 and dec.endswith(bytes([pad_len]) * pad_len):
                    unpadded = dec[:-pad_len]
                    r = racha_imprimible(unpadded)
                    if r > 20:
                        direct_hits.append(("DIRECT_AES_PKCS7", k_name, iv_name, t_name, unpadded))
                        print(f"!!! HIT DIRECT AES PKCS7 !!!: {unpadded}")
                else:
                    r = racha_imprimible(dec)
                    if r > 25:
                        direct_hits.append(("DIRECT_AES_NOPAD", k_name, iv_name, t_name, dec))
                        print(f"!!! HIT DIRECT AES NOPAD !!!: {dec[:30]}")
            except Exception:
                pass

# 4. Evaluación en OpenSSL KDF
ops_openssl = 0
secp_checks = 0
hits_openssl = []

targets_full = [
    ("trailing_96B", ct_trail),
    ("salph_full_96B", ct_salph),
    ("salph_block1_48B", block1_bytes),
]

for desc, cand in candidatos_pass:
    cand_bytes = cand.encode("utf-8") if isinstance(cand, str) else cand

    if isinstance(cand, str) and len(cand) == 64:
        try:
            val_bytes = bytes.fromhex(cand)
            secp_checks += 1
            is_match, wallet_id = check_secp256k1_privkey(val_bytes)
            if is_match:
                print(f"!!! HIT SECP256K1 ENCONTRADO !!!: {desc} -> {wallet_id}")
                hits_openssl.append(("SECP256K1", desc, wallet_id))
        except ValueError:
            pass

    forms = [
        ("raw", cand_bytes),
        ("sha256_hex", hashlib.sha256(cand_bytes).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(cand_bytes).digest()),
    ]

    for fname, fbytes in forms:
        for md in ["sha256", "md5"]:
            for tname, ct in targets_full:
                ops_openssl += 1
                r = evaluar_candidato_aes(ct, fbytes, md=md)
                if r is not None and (r.get("tipo") in ("ascii", "hex64", "wif") or r.get("racha", 0) > 40):
                    hits_openssl.append((desc, fname, md, tname, r))
                    print(f"!!! HIT OPENSSL ENCONTRADO !!!: {desc} ({fname}, md={md}, target={tname}) -> {r}")

print(f"\nResultados Exp 695:")
print(f"Operaciones Direct AES: {direct_ops}")
print(f"Operaciones OpenSSL KDF: {ops_openssl}")
print(f"Total operaciones evaluadas: {direct_ops + ops_openssl}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad encontrados: {len(direct_hits) + len(hits_openssl)}")
