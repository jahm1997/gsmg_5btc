"""
Exp 699: Desmantelamiento de la Constelación de los 7 Puntos Fijos (EHFDBFE = fdhbef + E):
Columna 13 (FEED), Fila 4 (HFD), Vértice (4,13)='D' e Isla (5,6)='B'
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

# 2. Las estructuras emergentes de los 7 Puntos Fijos
# Letras: E (2,13), H (4,7), F (4,10), D (4,13), B (5,6), F (8,13), E (12,13)
fp_seq = "EHFDBFE"
col13_feed = "FEED"
col13_seq = "EDFE"
row4_hfd = "HFD"
island_b = "B"
bef = "BEF"
fdh = "FDH"
fdhbef_e = "FDHBEFE"
fdhbefe_lower = "fdhbefe"

candidatos_pass = [
    ("fp_seq_raw", fp_seq),
    ("fp_seq_lower", fp_seq.lower()),
    ("fp_col13_feed", col13_feed),
    ("fp_col13_feed_lower", col13_feed.lower()),
    ("fp_row4_hfd", row4_hfd),
    ("fp_row4_hfd_lower", row4_hfd.lower()),
    ("fp_feed_hfd", "FEEDHFD"),
    ("fp_hfd_feed", "HFDFEED"),
    ("fp_feed_hfd_b", "FEEDHFDB"),
    ("fp_b_feed_hfd", "BFEEDHFD"),
    ("fp_fdhbefe", fdhbef_e),
    ("fp_fdhbefe_lower", fdhbefe_lower),
    ("fp_vertex_d", "D"),
    ("fp_bef_feed", "BEFFEED"),
    ("fp_bef_hfd", "BEFHFD"),
    ("fp_l_shape", "HFDEDFE"),
    ("fp_l_shape_b", "HFDEDFEB"),
    ("fp_all7_sorted", "BDEEFFH"),
]

# 3. Direct AES CBC con claves y vectores de inicialización derivados
keys_32 = [
    ("sha256_fp_seq", hashlib.sha256(fp_seq.encode("ascii")).digest()),
    ("sha256_feed_hfd_b", hashlib.sha256(b"FEEDHFDB").digest()),
    ("sha256_fdhbefe", hashlib.sha256(b"FDHBEFE").digest()),
    ("sha256_feed", hashlib.sha256(b"FEED").digest()),
    ("sha256_bef_feed", hashlib.sha256(b"BEFFEED").digest()),
]

ivs_16 = [
    ("md5_fp_seq", hashlib.md5(fp_seq.encode("ascii")).digest()),
    ("md5_feed", hashlib.md5(b"FEED").digest()),
    ("md5_hfd", hashlib.md5(b"HFD").digest()),
    ("md5_fdhbefe", hashlib.md5(b"FDHBEFE").digest()),
    ("zero_16", b"\x00" * 16),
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

print(f"\nResultados Exp 699:")
print(f"Operaciones Direct AES: {direct_ops}")
print(f"Operaciones OpenSSL KDF: {ops_openssl}")
print(f"Total operaciones evaluadas: {direct_ops + ops_openssl}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad encontrados: {len(direct_hits) + len(hits_openssl)}")
