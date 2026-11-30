"""
Test Criptografico: Reemplazo de 'bef' por '256' o letras b,e,f en dbbi y faed
"""
import base64
import hashlib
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
faed = data["faed"]

candidatos = []

# 1. Reemplazo literal de 'bef' -> '256'
c1 = dbbi.replace("bef", "256")
candidatos.append(("dbbi_bef_to_256", c1))

# 2. Reemplazo literal de 'beff' -> '256' o 'beff' -> '2566'
candidatos.append(("dbbi_beff_to_256", dbbi.replace("beff", "256")))
candidatos.append(("dbbi_beff_to_2566", dbbi.replace("beff", "2566")))

# 3. Mapeo a dígitos completo (1..9)
map_1based = {chr(ord('a') + i): str(i + 1) for i in range(9)}
dbbi_digits = "".join(map_1based.get(ch, ch) for ch in dbbi)
candidatos.append(("dbbi_digits_1_to_9", dbbi_digits))

# 4. Convertir dígitos a bytes:
# ¿Se pueden empaquetar los 91 dígitos en bytes?
# 91 dígitos decimales -> número grande entero -> bytes
try:
    val_int = int(dbbi_digits)
    val_bytes = val_int.to_bytes((val_int.bit_length() + 7) // 8, byteorder='big')
    candidatos.append(("dbbi_digits_int_bytes", val_bytes))
    print(f"dbbi_digits as int bit length: {val_int.bit_length()} bits, byte length: {len(val_bytes)}")
    # Probar como clave privada secp256k1 directa si tiene ~256 bits o truncado/pad a 32 bytes
    if len(val_bytes) >= 32:
        k32 = val_bytes[:32]
        res_secp = check_secp256k1_privkey(k32)
        print("dbbi_digits int first 32B secp256k1:", res_secp)
        k32_last = val_bytes[-32:]
        res_secp_last = check_secp256k1_privkey(k32_last)
        print("dbbi_digits int last 32B secp256k1:", res_secp_last)
except Exception as e:
    print("Error parsing digits int:", e)

# 5. Reemplazar b->2, e->5, f->6 en faed
faed_sub = faed.replace("b", "2").replace("e", "5").replace("f", "6")
candidatos.append(("faed_sub_bef", faed_sub))

# 6. Reemplazar b->2, e->5, f->6 en dbbi manteniendo el resto
dbbi_sub_bef_chars = dbbi.replace("b", "2").replace("e", "5").replace("f", "6")
candidatos.append(("dbbi_sub_bef_chars", dbbi_sub_bef_chars))

# 7. Cortar dbbi en 'bef' (256 como separador)
parts = dbbi.split("bef")
print(f"dbbi split by 'bef': {len(parts)} partes, longitudes: {[len(p) for p in parts]}")
candidatos.append(("dbbi_part0_before_bef", parts[0]))
candidatos.append(("dbbi_part1_after_bef", parts[1]))
candidatos.append(("dbbi_part0_sha256", hashlib.sha256(parts[0].encode("ascii")).hexdigest()))
candidatos.append(("dbbi_part1_sha256", hashlib.sha256(parts[1].encode("ascii")).hexdigest()))

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()

print(f"\nEvaluando {len(candidatos)} candidatos sobre ct_p32_trailing y ct_salphaseion...")
ops = 0
hits = []
for desc, cand in candidatos:
    cand_bytes = cand.encode("utf-8") if isinstance(cand, str) else cand
    forms = [
        ("raw", cand_bytes),
        ("sha256_hex", hashlib.sha256(cand_bytes).hexdigest().encode("ascii")),
        ("sha256_digest", hashlib.sha256(cand_bytes).digest()),
        ("md5_hex", hashlib.md5(cand_bytes).hexdigest().encode("ascii")),
    ]
    for fname, fbytes in forms:
        for md in ["sha256", "md5"]:
            ops += 2
            r1 = evaluar_candidato_aes(ct_trail, fbytes, md=md)
            if r1 is not None and (r1.get("tipo") in ("ascii", "hex64", "wif") or r1.get("racha", 0) > 40):
                hits.append((desc, fname, md, "trailing", r1))
            r2 = evaluar_candidato_aes(ct_salph, fbytes, md=md)
            if r2 is not None and (r2.get("tipo") in ("ascii", "hex64", "wif") or r2.get("racha", 0) > 40):
                hits.append((desc, fname, md, "salphaseion", r2))

print(f"Total ops evaluadas: {ops}")
print(f"Hits: {len(hits)}")
for h in hits:
    print(h)
