"""
Exp 693: Descifrado Sistemático por la Regla de Desfase -3 y Claves Derivadas de los Pares Delimitadores (HKEHE, EHBEB, BEF)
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

tail64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
tail59 = tail64.replace("X", "")

def a2i(c): return ord(c.upper()) - ord('A')
def i2a(n): return chr(ord('A') + (n % 26))
def shift_str(s, n):
    return "".join(i2a(a2i(c) + n) if c.isalpha() else c for c in s)

candidatos = []

# A. Desfase universal +3 y -3 sobre tail64 y tail59
for n in [3, -3, 4, -4, 7, -7, 10, -10, 1, -1]:
    candidatos.append((f"tail64_shift_{n}", shift_str(tail64, n)))
    candidatos.append((f"tail59_shift_{n}", shift_str(tail59, n)))

# B. Claves de los pares delimitadores 'X':
# M91: H, K, E, H, E -> "HKEHE"
# dbbi: e, h, b, e, b -> "EHBEB"
keys_delims = [
    "HKEHE",
    "EHBEB",
    "BEF",
    "SHABEF",
    "FDHBEF",
    "BEH",
    "EHB",
]

for k in keys_delims:
    # Vigenere sobre tail64
    vig64 = "".join(i2a(a2i(tail64[i]) - a2i(k[i % len(k)])) for i in range(len(tail64)))
    beau64 = "".join(i2a(a2i(k[i % len(k)]) - a2i(tail64[i])) for i in range(len(tail64)))
    candidatos.append((f"tail64_vig_{k}", vig64))
    candidatos.append((f"tail64_beau_{k}", beau64))

    # Vigenere sobre tail59 (sin X)
    vig59 = "".join(i2a(a2i(tail59[i]) - a2i(k[i % len(k)])) for i in range(len(tail59)))
    beau59 = "".join(i2a(a2i(k[i % len(k)]) - a2i(tail59[i])) for i in range(len(tail59)))
    candidatos.append((f"tail59_vig_{k}", vig59))
    candidatos.append((f"tail59_beau_{k}", beau59))

# C. Desfase de los 5 tramos individuales usando los pares específicos que los delimitan
segs = [
    ("seg0", "CPKWGBNA", 4),            # delimitado por (H, e) -> shift 4
    ("seg1", "DGJGDUNNVMPABTAFPAA", 7),  # delimitado por (K, h) -> shift 7
    ("seg2", "MJYLZBUWERDN", 1),         # delimitado por (E, b) -> shift 1
    ("seg3", "YDESKUOB", 4),             # delimitado por (H, e) -> shift 4
    ("seg4", "CAMVDJLQTSGA", 1),         # delimitado por (E, b) -> shift 1
]

# Ensamblado con shift positivo
ensamblado_pos = "".join(shift_str(s, n) for _, s, n in segs)
candidatos.append(("segs_paired_shift_pos", ensamblado_pos))

# Ensamblado con shift negativo
ensamblado_neg = "".join(shift_str(s, -n) for _, s, n in segs)
candidatos.append(("segs_paired_shift_neg", ensamblado_neg))

# Con 'X' intermedia
ensamblado_pos_x = "X".join(shift_str(s, n) for _, s, n in segs)
candidatos.append(("segs_paired_shift_pos_x", ensamblado_pos_x))

ensamblado_neg_x = "X".join(shift_str(s, -n) for _, s, n in segs)
candidatos.append(("segs_paired_shift_neg_x", ensamblado_neg_x))

# D. Hashes SHA-256 de todas las combinaciones generadas
for name, val in list(candidatos):
    h = hashlib.sha256(val.encode("ascii")).hexdigest()
    candidatos.append((f"sha256_{name}", h))

print(f"Total candidatos evaluados en Exp 693: {len(candidatos)}")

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

print(f"\nResultados Exp 693:")
print(f"Operaciones AES evaluadas: {ops_aes}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad encontrados: {len(hits)}")
