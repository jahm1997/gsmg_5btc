"""
Exp 691: Bipartición Criptográfica de Tail64 en 48 Chars (3 Bloques AES) + 16 Chars (1 Bloque AES / IV)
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

# 2. Partición exacta de tail64
tail64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
head48 = tail64[:48]  # 48 chars (termina en 'DESK')
tail16 = tail64[48:]  # 16 chars ('UOBXCAMVDJLQTSGA')

print(f"head48 ({len(head48)} chars): {head48}")
print(f"tail16 ({len(tail16)} chars): {tail16}")

candidatos_pass = [
    ("head48_raw", head48),
    ("head48_lower", head48.lower()),
    ("head48_sha256", hashlib.sha256(head48.encode("ascii")).hexdigest()),
    ("tail16_raw", tail16),
    ("tail16_lower", tail16.lower()),
    ("tail16_sha256", hashlib.sha256(tail16.encode("ascii")).hexdigest()),
    ("head48_plus_tail16", f"{head48}{tail16}"),
    ("tail16_plus_head48", f"{tail16}{head48}"),
    ("desk_tail16", f"DESK{tail16}"),
    ("tail16_desk", f"{tail16}DESK"),
]

# 3. Descifrado directo con Key y IV crudos (sin OpenSSL KDF)
# Para cada candado, separamos salt y ciphertext
# OpenSSL format: [8 bytes 'Salted__'] [8 bytes Salt] [N*16 bytes Ciphertext]
salt_trail = ct_trail[8:16]
payload_trail = ct_trail[16:]

salt_salph = ct_salph[8:16]
payload_salph = ct_salph[16:]

salt_b1 = block1_bytes[8:16]
payload_b1 = block1_bytes[16:]

direct_hits = []
direct_ops = 0

# Generamos candidatos de 32 bytes para KEY y 16 bytes para IV
keys_32 = [
    ("sha256_head48", hashlib.sha256(head48.encode("ascii")).digest()),
    ("sha256_head48_lower", hashlib.sha256(head48.lower().encode("ascii")).digest()),
    ("head48_first32", head48[:32].encode("ascii")),
    ("head48_last32", head48[16:].encode("ascii")),
    ("sha256_tail64", hashlib.sha256(tail64.encode("ascii")).digest()),
]

ivs_16 = [
    ("tail16_raw", tail16.encode("ascii")),
    ("tail16_lower", tail16.lower().encode("ascii")),
    ("md5_tail16", hashlib.md5(tail16.encode("ascii")).digest()),
    ("salt_trail", salt_trail),
    ("salt_salph", salt_salph),
    ("zero_iv", b"\x00" * 16),
]

targets_payload = [
    ("trailing_payload", payload_trail),
    ("salph_payload", payload_salph),
    ("block1_payload", payload_b1),
]

for k_name, k_bytes in keys_32:
    for iv_name, iv_bytes in ivs_16:
        for t_name, p_bytes in targets_payload:
            direct_ops += 1
            try:
                cipher = Cipher(algorithms.AES(k_bytes), modes.CBC(iv_bytes))
                decryptor = cipher.decryptor()
                dec = decryptor.update(p_bytes) + decryptor.finalize()
                
                # Probar unpad PKCS7
                pad_len = dec[-1]
                if 1 <= pad_len <= 16 and dec.endswith(bytes([pad_len]) * pad_len):
                    unpadded = dec[:-pad_len]
                    racha = racha_imprimible(unpadded)
                    if racha > 20:
                        direct_hits.append(("DIRECT_AES_PKCS7", k_name, iv_name, t_name, unpadded))
                        print(f"!!! HIT DIRECT AES PKCS7 !!! {k_name} + {iv_name} on {t_name}: {unpadded}")
                else:
                    racha = racha_imprimible(dec)
                    if racha > 25:
                        direct_hits.append(("DIRECT_AES_NOPAD", k_name, iv_name, t_name, dec))
                        print(f"!!! HIT DIRECT AES NOPAD !!! {k_name} + {iv_name} on {t_name}: {dec[:30]}")
            except Exception:
                pass

# 4. Evaluación en OpenSSL KDF estándar con los candidatos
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

print(f"\nResultados Exp 691:")
print(f"Operaciones Direct AES (Key 32B + IV 16B): {direct_ops}")
print(f"Operaciones OpenSSL KDF: {ops_openssl}")
print(f"Total operaciones evaluadas: {direct_ops + ops_openssl}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad encontrados: {len(direct_hits) + len(hits_openssl)}")
