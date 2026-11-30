"""
Exp 688: Inversión de Bits del Autor (Bit-Reversal + Reverse String), Reemplazo Hex Recursivo y Acoplamiento 8-Bytes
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
tail64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
s0 = "VOZIJBDTIQBRGVEOMZNBCYOUWONXCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"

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

candidatos = []

# ==============================================================================
# HIPÓTESIS 1: MÉTODO EXACTO DEL AUTOR (Mensaje 8446): Invertir bits de cada byte + leer al revés
# ==============================================================================
def bit_reverse_byte(b):
    # invierte los 8 bits de un byte (e.g. 0b10000000 -> 0b00000001)
    res = 0
    for i in range(8):
        if (b >> i) & 1:
            res |= (1 << (7 - i))
    return res

def author_decode(raw_bytes):
    # Invertir bits de cada byte
    rev_bits = bytes(bit_reverse_byte(b) for b in raw_bytes)
    # Leer al revés
    return rev_bits[::-1]

# Aplicar método del autor sobre dbbi (como ascii bytes)
dbbi_bytes = dbbi.encode("ascii")
dbbi_author = author_decode(dbbi_bytes)
candidatos.append(("dbbi_author_bitrev", dbbi_author))

# Sobre s0
s0_bytes = s0.encode("ascii")
s0_author = author_decode(s0_bytes)
candidatos.append(("s0_author_bitrev", s0_author))

# Sobre tail64
t64_bytes = tail64.encode("ascii")
t64_author = author_decode(t64_bytes)
candidatos.append(("tail64_author_bitrev", t64_author))

# Sobre P0 (49 chars) y P1 (39 chars)
p0_bytes = dbbi[:49].encode("ascii")
p1_bytes = dbbi[52:].encode("ascii")
candidatos.append(("p0_author_bitrev", author_decode(p0_bytes)))
candidatos.append(("p1_author_bitrev", author_decode(p1_bytes)))

# ==============================================================================
# HIPÓTESIS 2: ACOPLAMIENTO 8-BYTES DE TRAMO 0 (CPKWGBNA) Y TRAMO 3 (YDESKUOB)
# ==============================================================================
b0 = "CPKWGBNA"
b3 = "YDESKUOB"
def a2i(c): return ord(c.upper()) - ord('A')
def i2a(n): return chr(ord('A') + (n % 26))

vig_diff1 = "".join(i2a(a2i(b3[i]) - a2i(b0[i])) for i in range(8)) # WOUWETBB
vig_diff2 = "".join(i2a(a2i(b0[i]) - a2i(b3[i])) for i in range(8)) # EMGEWHZZ
vig_add   = "".join(i2a(a2i(b0[i]) + a2i(b3[i])) for i in range(8)) # ASOOQVBB

candidatos.append(("b3_minus_b0_WOUWETBB", vig_diff1))
candidatos.append(("b0_minus_b3_EMGEWHZZ", vig_diff2))
candidatos.append(("b0_plus_b3_ASOOQVBB", vig_add))

# XOR directo de los dos bloques de 8 bytes
xor_8 = bytes(ord(b0[i]) ^ ord(b3[i]) for i in range(8))
candidatos.append(("b0_xor_b3", xor_8))

# ==============================================================================
# HIPÓTESIS 3: RECURSIVIDAD HEXADECIMAL (Reemplazo de separadores g, h, i)
# ==============================================================================
# Mapeo a..f como hex, y g,h,i como ceros / separadores
# Variante 1: g,h,i como ceros '0'
dbbi_hex_0 = "".join(c if c in "abcdef" else "0" for c in dbbi)
candidatos.append(("dbbi_hex_zeros", dbbi_hex_0))

# Variante 2: g=0, h=8, i=f (distribución uniforme de escala)
map_ghi = {"g": "0", "h": "8", "i": "f"}
dbbi_hex_scale = "".join(map_ghi.get(c, c) for c in dbbi)
candidatos.append(("dbbi_hex_scale", dbbi_hex_scale))

# Variante 3: Eliminar g, h, i dejando solo los 68 caracteres hex (34 bytes)
dbbi_pure_hex = "".join(c for c in dbbi if c in "abcdef")
candidatos.append(("dbbi_pure_hex_68", dbbi_pure_hex))
# Los 32 primeros bytes (64 hex) y los 32 últimos bytes
candidatos.append(("dbbi_pure_hex_first64", dbbi_pure_hex[:64]))
candidatos.append(("dbbi_pure_hex_last64", dbbi_pure_hex[4:]))

# SHA-256 de todas las cadenas de texto
for name, val in list(candidatos):
    if isinstance(val, str):
        candidatos.append((f"sha256_{name}", hashlib.sha256(val.encode("ascii")).hexdigest()))
    elif isinstance(val, bytes):
        candidatos.append((f"sha256_{name}", hashlib.sha256(val).hexdigest()))

print(f"Total candidatos evaluados en Exp 688: {len(candidatos)}")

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

print(f"\nResultados Exp 688:")
print(f"Operaciones AES evaluadas: {ops_aes}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad: {len(hits)}")
