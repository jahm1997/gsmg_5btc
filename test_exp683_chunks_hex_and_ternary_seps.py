"""
Exp 683: Analisis Matematico de los 16 Chunks Hexadecimales y 15 Separadores Ternarios de dbbi
"""
import base64
import hashlib
from itertools import combinations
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
    import json
    data = json.load(f)

dbbi = data["dbbi"]

chunks = ['dbb', 'bfb', 'ccbe', 'b', 'abebe', 'be', 'e', 'ebebb', 'e', 'eb', 'fbabfd', 'beffcdbbfccc', 'bfbee', 'ecbedc', 'bfbff', 'beeeabe']
seps = ['i', 'h', 'g', 'ih', 'ih', 'gg', 'g', 'g', 'hh', 'hh', 'h', 'g', 'gg', 'i', 'gig']

assert len(chunks) == 16
assert len(seps) == 15
joined_hex = "".join(chunks)
assert len(joined_hex) == 68

print("Joined hex (68 chars):", joined_hex)

# 1. Ventanas de 64 caracteres de joined_hex (32 bytes exactos)
# Hay 5 ventanas continuas de longitud 64 en 68 caracteres: offset 0..4
secp_hits = []
for offset in range(5):
    sub64 = joined_hex[offset:offset+64]
    try:
        k_bytes = bytes.fromhex(sub64)
        res = check_secp256k1_privkey(k_bytes)
        if res[0]:
            secp_hits.append((f"window_offset_{offset}", sub64, res))
            print("🎉 ¡HIT SECP256K1 en ventana continua!", offset, res)
    except Exception as e:
        pass

# 2. ¿Qué pasa si eliminamos exactamente un chunk de 4 caracteres, o dos chunks de 2+2, etc.?
# Total hex = 68. Para obtener 64 chars, necesitamos eliminar exactamente 4 caracteres.
# Opciones para eliminar 4 caracteres entre los 16 chunks:
# a) Eliminar Chunk 2 ('ccbe', len 4) -> quedan 64 chars!
# b) Eliminar Chunk 5 ('be', len 2) + Chunk 9 ('eb', len 2) -> 2+2=4 chars!
# c) Eliminar Chunk 3 ('b', len 1) + Chunk 0 ('dbb', len 3) -> 1+3=4 chars!
# d) Eliminar Chunk 3 ('b', len 1) + Chunk 1 ('bfb', len 3) -> 1+3=4 chars!
# e) Eliminar Chunk 6 ('e', len 1) + Chunk 0 ('dbb', len 3) -> 1+3=4 chars!
# f) Eliminar Chunk 8 ('e', len 1) + Chunk 0 ('dbb', len 3) -> 1+3=4 chars!

# Busquemos todas las combinaciones de chunks cuya suma de longitudes sea 4:
chunk_indices = list(range(16))
for r in range(1, 5):
    for to_remove in combinations(chunk_indices, r):
        if sum(len(chunks[idx]) for idx in to_remove) == 4:
            # Construir cadena de 64 caracteres omitiendo estos chunks
            kept = [chunks[i] for i in range(16) if i not in to_remove]
            s64 = "".join(kept)
            assert len(s64) == 64
            try:
                k_bytes = bytes.fromhex(s64)
                res = check_secp256k1_privkey(k_bytes)
                if res[0]:
                    secp_hits.append((f"remove_chunks_{to_remove}", s64, res))
                    print("🎉 ¡HIT SECP256K1 al remover chunks!", to_remove, res)
            except Exception:
                pass

print(f"Total hits SECP256K1 probados en combinaciones de 64 hex chars: {len(secp_hits)}")

# 3. Interpretación Ternaria de los 15 Separadores
# g=0, h=1, i=2
map_ternary = {'g': 0, 'h': 1, 'i': 2}
ternary_vals = []
for s in seps:
    val = 0
    for ch in s:
        val = val * 3 + map_ternary[ch]
    ternary_vals.append(val)
print("15 Separadores en Ternario:", ternary_vals)

# ¿Qué pasa si sumamos o aplicamos los valores ternarios como offsets a los chunks?
# O si los 15 valores ternarios forman una clave de 15 bytes/caracteres:
ternary_chars = "".join(str(v) for v in ternary_vals)
print("Ternary chars string:", ternary_chars)

# 4. Modulación Hexadecimal de dbbi con a..f = 10..15 y g,h,i = 0,1,2 (o 16,17,18)
# Evaluar candidatos sobre los candados AES ct_trail y ct_salph
ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()

candidatos_aes = [
    ("joined_hex_68", joined_hex),
    ("ternary_15_string", ternary_chars),
    ("ternary_15_bytes", bytes(ternary_vals)),
    ("dbbi_no_ghi", joined_hex),
    ("dbbi_ghi_only", "".join(seps)),
]

# Probar las 5 ventanas de 64 hex chars como claves de texto y claves raw
for offset in range(5):
    sub64 = joined_hex[offset:offset+64]
    candidatos_aes.append((f"win64_{offset}", sub64))
    try:
        candidatos_aes.append((f"win64_{offset}_rawbytes", bytes.fromhex(sub64)))
    except Exception:
        pass

# Probar candidatos AES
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

print(f"\nOperaciones AES evaluadas: {ops}")
print(f"Hits AES encontrados: {len(aes_hits)}")
for h in aes_hits:
    print(h)
