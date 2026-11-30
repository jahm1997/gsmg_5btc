"""
Exp 700: El Gran Ensamblaje Maestro Unificado - Fusión de los 4 Rincones, los 7 Puntos Fijos y el Filtro Biyectivo faed/dbbi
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

dbbi = soup["dbbi"]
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

# 2. Vectores maestros anatómicos
tail64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
head48 = tail64[:48]  # Termina en DESK
tail16 = tail64[48:]  # Inicia en UOB

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_1idx = [p for p in range(2, 571) if is_prime(p)]
faed_primes_104 = "".join(faed[p - 1] for p in primes_1idx)
kept_a_48 = "".join(faed_primes_104[i] for i in range(104) if abba1[i] == 'a')
kept_b_56 = "".join(faed_primes_104[i] for i in range(104) if abba1[i] == 'b')

feed = "FEED"
hfd = "HFD"
bef = "BEF"
island_b = "B"
diag = "FUBCDORA.LETHI"

def a2i(c): return ord(c.upper()) - ord('A')
def i2a(n): return chr(ord('A') + (n % 26))

candidatos_pass = []

# A. Fusión Modular entre los dos vectores maestros de 48 caracteres (head48 de dbbi y kept_a de faed)
vig_48_fwd = "".join(i2a(a2i(head48[i]) - a2i(kept_a_48[i])) for i in range(48))
vig_48_rev = "".join(i2a(a2i(kept_a_48[i]) - a2i(head48[i])) for i in range(48))
add_48     = "".join(i2a(a2i(head48[i]) + a2i(kept_a_48[i])) for i in range(48))
xor_48     = bytes(ord(head48[i]) ^ ord(kept_a_48[i]) for i in range(48))

candidatos_pass.append(("unified_vig_48_fwd", vig_48_fwd))
candidatos_pass.append(("unified_vig_48_rev", vig_48_rev))
candidatos_pass.append(("unified_add_48", add_48))

# B. Ensamble de 64 caracteres (48 + tail16)
candidatos_pass.append(("unified_64_fwd", f"{vig_48_fwd}{tail16}"))
candidatos_pass.append(("unified_64_rev", f"{vig_48_rev}{tail16}"))
candidatos_pass.append(("unified_64_add", f"{add_48}{tail16}"))

# C. Modulación con los Puntos Fijos (FEED, HFD, BEF)
for k_fix in [feed, hfd, bef, "FEEDHFDB", "FDHBEFE"]:
    mod_fwd = "".join(i2a(a2i(vig_48_fwd[i]) - a2i(k_fix[i % len(k_fix)])) for i in range(48))
    mod_rev = "".join(i2a(a2i(vig_48_rev[i]) - a2i(k_fix[i % len(k_fix)])) for i in range(48))
    candidatos_pass.append((f"unified_mod_{k_fix}_fwd", mod_fwd))
    candidatos_pass.append((f"unified_mod_{k_fix}_rev", mod_rev))
    candidatos_pass.append((f"unified_mod_{k_fix}_64_fwd", f"{mod_fwd}{tail16}"))

# D. Pipeline SalPhaseIon: sha256(our_first_hint) y sha256(ans)
for name, s in list(candidatos_pass):
    h = hashlib.sha256(s.encode("ascii")).hexdigest()
    candidatos_pass.append((f"sha256_{name}", h))
    candidatos_pass.append((f"shabef_ans_{name}", hashlib.sha256(f"ans{s}".encode("ascii")).hexdigest()))

print(f"Total candidatos generados en Exp 700: {len(candidatos_pass)}")

# 3. Direct AES CBC con claves y vectores de inicialización derivados
keys_32 = [
    ("sha256_vig48_fwd", hashlib.sha256(vig_48_fwd.encode("ascii")).digest()),
    ("sha256_vig48_rev", hashlib.sha256(vig_48_rev.encode("ascii")).digest()),
    ("sha256_add48", hashlib.sha256(add_48.encode("ascii")).digest()),
    ("xor48_first32", xor_48[:32]),
    ("xor48_last32", xor_48[16:]),
    ("sha256_feed_hfd_b", hashlib.sha256(b"FEEDHFDB").digest()),
]

ivs_16 = [
    ("tail16_raw", tail16.encode("ascii")),
    ("md5_tail16", hashlib.md5(tail16.encode("ascii")).digest()),
    ("xor48_iv", xor_48[:16]),
    ("md5_feed", hashlib.md5(b"FEED").digest()),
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

# 4. Evaluación en OpenSSL KDF y Verificación SECP256k1 en ambas billeteras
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

    # Verificación en el oráculo elíptico SECP256k1 para claves de 64 hex o 32 bytes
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

print(f"\nResultados Exp 700:")
print(f"Operaciones Direct AES: {direct_ops}")
print(f"Operaciones OpenSSL KDF: {ops_openssl}")
print(f"Total operaciones evaluadas: {direct_ops + ops_openssl}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad encontrados: {len(direct_hits) + len(hits_openssl)}")
