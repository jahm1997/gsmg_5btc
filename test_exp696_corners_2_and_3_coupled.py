"""
Exp 696: Desmantelamiento Acoplado de los Rincones 2 y 3 (Top-Right M91 vs Bottom-Left dbbi): QBRG YOUW GBNA UNNV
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

# 2. Las 16 celdas de Beaufort generadas por el espejo R2 <-> R3
beau_rows = [
    "QBRG",
    "YOUW",
    "GBNA",
    "UNNV",
]

m91_r2 = "MANAKTHIVATELONG"
dbbi_r3 = "cibfbhbbebgageeb"
beau_16 = "".join(beau_rows)
beau_col_16 = "".join("".join(beau_rows[r][c] for r in range(4)) for c in range(4))

candidatos_pass = [
    ("beau_r2_r3_16", beau_16),
    ("beau_r2_r3_col_16", beau_col_16),
    ("beau_r2_r3_lower", beau_16.lower()),
    ("beau_r2_r3_col_lower", beau_col_16.lower()),
    ("m91_top_right_16", m91_r2),
    ("m91_top_right_lower", m91_r2.lower()),
    ("dbbi_bottom_left_16", dbbi_r3),
    ("dbbi_bottom_left_upper", dbbi_r3.upper()),
    ("beau_youw_gbna_unnv", "YOUWGBNAUNNV"),
    ("beau_youw_gbna_unnv_lower", "youwgbnaunnv"),
    ("youw_won", "YOUWON"),
    ("manage_this_private_belong", "MANAGETHISPRIVATEBELONG"),
    ("manage_this_private_belong_lower", "managethisprivatebelong"),
]

# 3. Direct AES CBC con las variantes de 16 bytes como IV / KEY
keys_32 = [
    ("sha256_beau_16", hashlib.sha256(beau_16.encode("ascii")).digest()),
    ("sha256_m91_r2", hashlib.sha256(m91_r2.encode("ascii")).digest()),
    ("sha256_dbbi_r3", hashlib.sha256(dbbi_r3.encode("ascii")).digest()),
    ("sha256_youw_gbna_unnv", hashlib.sha256(b"YOUWGBNAUNNV").digest()),
    ("sha256_manage_belong", hashlib.sha256(b"MANAGETHISPRIVATEBELONG").digest()),
]

ivs_16 = [
    ("iv_beau_16", beau_16.encode("ascii")),
    ("iv_m91_r2", m91_r2.encode("ascii")),
    ("iv_dbbi_r3", dbbi_r3.encode("ascii")),
    ("md5_beau_16", hashlib.md5(beau_16.encode("ascii")).digest()),
    ("md5_m91_r2", hashlib.md5(m91_r2.encode("ascii")).digest()),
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

print(f"\nResultados Exp 696:")
print(f"Operaciones Direct AES: {direct_ops}")
print(f"Operaciones OpenSSL KDF: {ops_openssl}")
print(f"Total operaciones evaluadas: {direct_ops + ops_openssl}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad encontrados: {len(direct_hits) + len(hits_openssl)}")
