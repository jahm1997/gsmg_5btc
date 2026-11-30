"""
Exp 682: Recursividad, Intercalado (Zipper), Interpretación Hexadecimal y Manipulación 7x7 de dbbi
"""
import base64
import hashlib
import json
import re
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
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
s0 = "VOZIJBDTIQBRGVEOMZNBCYOUWONXCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"

# 1. Controles positivos
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p2, h_p2, md="sha256")["racha"] >= 600

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p32, h_p32, md="sha256")["racha"] >= 400
print("Controles Fase 2 y Fase 3.2: PASS 100%")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()

candidatos = []
secp_checks = []

# ==============================================================================
# VÍA 1: INTERCALADO (ZIPPER) RECURSIVO ENTRE M91, DBBI Y S0
# ==============================================================================
# Intercalado 1 a 1 de M91 y dbbi (182 caracteres)
zipper_m91_dbbi = "".join(m + d for m, d in zip(M91, dbbi))
zipper_dbbi_m91 = "".join(d + m for m, d in zip(M91, dbbi))
candidatos.append(("zipper_m91_dbbi", zipper_m91_dbbi))
candidatos.append(("zipper_dbbi_m91", zipper_dbbi_m91))

# Intercalado de s0 con dbbi
zipper_s0_dbbi = "".join(s + d for s, d in zip(s0, dbbi))
zipper_dbbi_s0 = "".join(d + s for s, d in zip(s0, dbbi))
candidatos.append(("zipper_s0_dbbi", zipper_s0_dbbi))
candidatos.append(("zipper_dbbi_s0", zipper_dbbi_s0))

# Intercalado de s0 con M91
zipper_s0_m91 = "".join(s + m for s, m in zip(s0, M91))
candidatos.append(("zipper_s0_m91", zipper_s0_m91))

# Intercalado de la cola de 64 chars de s0 con la parte correspondiente de dbbi
tail64_s0 = s0[27:]
tail64_dbbi = dbbi[27:]
zipper_tail64 = "".join(s + d for s, d in zip(tail64_s0, tail64_dbbi))
candidatos.append(("zipper_tail64", zipper_tail64))

# ==============================================================================
# VÍA 2: RECURSIVIDAD MODULAR (SEGUNDO ORDEN DE BEAUFORT / VIGENÈRE)
# ==============================================================================
# B1 = (dbbi - M91) mod 26 = s0
# ¿Qué pasa si restamos s0 con dbbi de nuevo? (B2 = (s0 - dbbi) mod 26)
b2_s0_dbbi = "".join(chr((ord(s.lower()) - ord(d.lower())) % 26 + ord('a')) for s, d in zip(s0, dbbi))
b2_dbbi_s0 = "".join(chr((ord(d.lower()) - ord(s.lower())) % 26 + ord('a')) for s, d in zip(s0, dbbi))
b2_s0_m91 = "".join(chr((ord(s.lower()) - ord(m.lower())) % 26 + ord('a')) for s, m in zip(s0, M91))
b2_m91_s0 = "".join(chr((ord(m.lower()) - ord(s.lower())) % 26 + ord('a')) for s, m in zip(s0, M91))

candidatos.append(("b2_s0_dbbi", b2_s0_dbbi))
candidatos.append(("b2_dbbi_s0", b2_dbbi_s0))
candidatos.append(("b2_s0_m91", b2_s0_m91))
candidatos.append(("b2_m91_s0", b2_m91_s0))

# Vigenère canónico de primer orden: (M91 - dbbi) mod 26 y (M91 + dbbi) mod 26
vig_sub = "".join(chr((ord(m.lower()) - ord(d.lower())) % 26 + ord('a')) for m, d in zip(M91, dbbi))
vig_add = "".join(chr((ord(m.lower()) - ord('a') + ord(d.lower()) - ord('a')) % 26 + ord('a')) for m, d in zip(M91, dbbi))
candidatos.append(("vig_sub_m91_dbbi", vig_sub))
candidatos.append(("vig_add_m91_dbbi", vig_add))

print("b2_s0_dbbi:", b2_s0_dbbi[:30])
print("vig_sub:", vig_sub[:30])
print("vig_add:", vig_add[:30])

# ==============================================================================
# VÍA 3: HEXADECIMAL ESCONDIDO EN DBBI
# ==============================================================================
# Las letras de dbbi son a..i. Las letras a..f son dígitos hexadecimales válidos (10..15 o 0..5).
# ¿Qué pasa si tratamos g, h, i como separadores y extraemos los tokens puramente hexadecimales?
hex_tokens = re.findall(r'[a-f]+', dbbi)
print(f"Tokens puramente hexadecimales en dbbi: {len(hex_tokens)} tokens")
print("Hex tokens:", hex_tokens)
joined_hex = "".join(hex_tokens)
print(f"Joined hex length: {len(joined_hex)} chars")
candidatos.append(("joined_hex_raw", joined_hex))

# Si joined_hex tiene 68 caracteres, ¿son 34 bytes?
if len(joined_hex) % 2 == 0:
    try:
        h_bytes = bytes.fromhex(joined_hex)
        candidatos.append(("joined_hex_bytes", h_bytes))
        # Probar como clave secp256k1 si tomamos los primeros 32 bytes o últimos 32 bytes
        if len(h_bytes) >= 32:
            secp_checks.append(("joined_hex_first32", h_bytes[:32]))
            secp_checks.append(("joined_hex_last32", h_bytes[-32:]))
    except Exception as e:
        print("Hex parse error:", e)

# ¿Qué pasa si dbbi en base 9 se convierte a hexadecimal directo?
# 91 chars en base 9 con a=0..i=8
val_base9_0 = 0
for ch in dbbi:
    val_base9_0 = val_base9_0 * 9 + (ord(ch) - ord('a'))
hex_base9_0 = hex(val_base9_0)[2:]
print(f"dbbi as base-9 (a=0): {len(hex_base9_0)} hex chars")
candidatos.append(("dbbi_hex_base9_0", hex_base9_0))

# Con a=1..i=9
val_base9_1 = 0
for ch in dbbi:
    val_base9_1 = val_base9_1 * 9 + (ord(ch) - ord('a') + 1)
hex_base9_1 = hex(val_base9_1)[2:]
print(f"dbbi as base-9 (a=1): {len(hex_base9_1)} hex chars")
candidatos.append(("dbbi_hex_base9_1", hex_base9_1))

# Evaluar bytes de hex_base9_0 y hex_base9_1
for hname, hval in [("b9_0", hex_base9_0), ("b9_1", hex_base9_1)]:
    if len(hval) % 2 != 0:
        hval_padded = "0" + hval
    else:
        hval_padded = hval
    try:
        b_val = bytes.fromhex(hval_padded)
        if len(b_val) >= 32:
            secp_checks.append((f"secp_{hname}_first32", b_val[:32]))
            secp_checks.append((f"secp_{hname}_last32", b_val[-32:]))
    except Exception as e:
        pass

# ==============================================================================
# VÍA 4: MANIPULACIÓN GEOMÉTRICA DE LA MATRIZ 7x7 (P0, 49 CARACTERES)
# ==============================================================================
p0 = dbbi[:49]
assert len(p0) == 49
grid7 = [list(p0[r*7:(r+1)*7]) for r in range(7)]

# Transpuesta de 7x7
grid7_T = [[grid7[c][r] for c in range(7)] for r in range(7)]
p0_transp = "".join("".join(row) for row in grid7_T)
candidatos.append(("p0_7x7_transp", p0_transp))

# Rotación 90° de 7x7
grid7_90 = [[grid7[6-c][r] for c in range(7)] for r in range(7)]
p0_rot90 = "".join("".join(row) for row in grid7_90)
candidatos.append(("p0_7x7_rot90", p0_rot90))

# Rotación 180° de 7x7
p0_rot180 = p0[::-1]
candidatos.append(("p0_7x7_rot180", p0_rot180))

# Rotación 270° de 7x7
grid7_270 = [[grid7[c][6-r] for c in range(7)] for r in range(7)]
p0_rot270 = "".join("".join(row) for row in grid7_270)
candidatos.append(("p0_7x7_rot270", p0_rot270))

# Lectura en espiral de 7x7 (de afuera hacia el centro)
spiral7 = []
top, bottom, left, right = 0, 6, 0, 6
while top <= bottom and left <= right:
    for c in range(left, right + 1): spiral7.append(grid7[top][c])
    top += 1
    for r in range(top, bottom + 1): spiral7.append(grid7[r][right])
    right -= 1
    if top <= bottom:
        for c in range(right, left - 1, -1): spiral7.append(grid7[bottom][c])
        bottom -= 1
    if left <= right:
        for r in range(bottom, top - 1, -1): spiral7.append(grid7[r][left])
        left += 1
p0_spiral = "".join(spiral7)
candidatos.append(("p0_7x7_spiral", p0_spiral))

print("p0_transp:", p0_transp[:30])
print("p0_spiral:", p0_spiral[:30])

# Acoplamiento de p0 transformado con p1 (39 chars) mediado por bef
p1 = dbbi[52:]
for p0_name, p0_str in [("transp", p0_transp), ("rot90", p0_rot90), ("rot180", p0_rot180), ("spiral", p0_spiral)]:
    dbbi_remounted = f"{p0_str}bef{p1}"
    candidatos.append((f"remount_{p0_name}", dbbi_remounted))
    # Y restado con M91
    b_remount = "".join(chr((ord(d.lower()) - ord(m.lower())) % 26 + ord('A')) for d, m in zip(dbbi_remounted, M91))
    candidatos.append((f"beaufort_remount_{p0_name}", b_remount))

# ==============================================================================
# VÍA 5: VERIFICACIÓN SECP256K1 DIRECTA
# ==============================================================================
print(f"\n--- Verificación SECP256K1 ({len(secp_checks)} candidatos) ---")
secp_hits = []
for name, kbytes in secp_checks:
    res = check_secp256k1_privkey(kbytes)
    if res[0]:
        secp_hits.append((name, res))
        print("🎉 ¡HIT SECP256K1!:", name, res)
print(f"Hits SECP256K1: {len(secp_hits)}")

# ==============================================================================
# VÍA 6: EVALUACIÓN AES SOBRE CANDADOS REALES
# ==============================================================================
print(f"\n--- Evaluación AES ({len(candidatos)} candidatos base) ---")
ops = 0
aes_hits = []
for desc, cand in candidatos:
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

print(f"Total operaciones AES evaluadas: {ops}")
print(f"Hits AES encontrados: {len(aes_hits)}")
for h in aes_hits:
    print("AES HIT:", h)
