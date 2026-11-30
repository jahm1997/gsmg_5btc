"""
Exp 698: Desmantelamiento de faed (570 Chars), los 104 Primos Anatómicos y el Filtro Biyectivo abba1 (48 'a' / 56 'b')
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

faed = soup["faed"]
abba1 = soup["abba1"]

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

tail64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
head48 = tail64[:48]

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

# 2. Extracción de los 104 primos de faed
primes_1idx = [p for p in range(2, 571) if is_prime(p)]
faed_primes_104 = "".join(faed[p - 1] for p in primes_1idx)

# Filtro biyectivo por abba1:
# 'a' (48 veces) y 'b' (56 veces)
kept_a_48 = "".join(faed_primes_104[i] for i in range(104) if abba1[i] == 'a')
kept_b_56 = "".join(faed_primes_104[i] for i in range(104) if abba1[i] == 'b')

print(f"faed_primes_104: {len(faed_primes_104)} chars")
print(f"kept_a_48      : {len(kept_a_48)} chars -> {kept_a_48}")
print(f"kept_b_56      : {len(kept_b_56)} chars -> {kept_b_56}")

def a2i(c): return ord(c.upper()) - ord('A')
def i2a(n): return chr(ord('A') + (n % 26))

# Acoplamiento de las 48 letras de kept_a contra las 48 letras de head48 (de tail64)
sub_fwd_48 = "".join(i2a(a2i(head48[i]) - a2i(kept_a_48[i])) for i in range(48))
sub_rev_48 = "".join(i2a(a2i(kept_a_48[i]) - a2i(head48[i])) for i in range(48))
add_48     = "".join(i2a(a2i(head48[i]) + a2i(kept_a_48[i])) for i in range(48))

candidatos_pass = [
    ("faed_primes_104", faed_primes_104),
    ("faed_primes_104_upper", faed_primes_104.upper()),
    ("kept_a_48", kept_a_48),
    ("kept_a_48_upper", kept_a_48.upper()),
    ("kept_b_56", kept_b_56),
    ("kept_b_56_upper", kept_b_56.upper()),
    ("sub_head48_minus_kepta", sub_fwd_48),
    ("sub_kepta_minus_head48", sub_rev_48),
    ("add_head48_plus_kepta", add_48),
    ("shabef_kepta", hashlib.sha256(kept_a_48.encode("ascii")).hexdigest()),
    ("shabef_keptb", hashlib.sha256(kept_b_56.encode("ascii")).hexdigest()),
    ("shabef_faed104", hashlib.sha256(faed_primes_104.encode("ascii")).hexdigest()),
    ("shabefanstoo_kepta", hashlib.sha256(f"ans{kept_a_48}".encode("ascii")).hexdigest()),
    ("faed_raw_570", faed),
]

# 3. Direct AES CBC con kept_a_48 y head48
keys_32 = [
    ("sha256_kepta_48", hashlib.sha256(kept_a_48.encode("ascii")).digest()),
    ("sha256_keptb_56", hashlib.sha256(kept_b_56.encode("ascii")).digest()),
    ("sha256_sub_fwd_48", hashlib.sha256(sub_fwd_48.encode("ascii")).digest()),
    ("kepta_first32", kept_a_48[:32].encode("ascii")),
]

ivs_16 = [
    ("kepta_last16", kept_a_48[32:].encode("ascii")),
    ("md5_kepta", hashlib.md5(kept_a_48.encode("ascii")).digest()),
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

print(f"\nResultados Exp 698:")
print(f"Operaciones Direct AES: {direct_ops}")
print(f"Operaciones OpenSSL KDF: {ops_openssl}")
print(f"Total operaciones evaluadas: {direct_ops + ops_openssl}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad encontrados: {len(direct_hits) + len(hits_openssl)}")
