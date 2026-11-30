"""
Exp 692: Las Frases Maestras de M91 (FUNDS TO LIVE, HALF AND BETTER HALF) y su Acoplamiento con Tramo 4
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

def a2i(c): return ord(c.upper()) - ord('A')
def i2a(n): return chr(ord('A') + (n % 26))

candidatos = []

# Frases maestras de M91
phrases = [
    "fundstolive",
    "FUNDS TO LIVE",
    "fundstolive.",
    "dfundstolive",
    "theyalsoneedfundstolive",
    "needfundstolive",
    "halfandbetterhalf",
    "HALF AND BETTER HALF",
    "incaseyoumanagetocrackthis",
    "IN CASE YOU MANAGE TO CRACK THIS",
    "theprivatekeysbelongtohalfandbetterhalf",
    "theprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "privatekeysbelongtohalfandbetterhalf",
    "betterhalf",
    "BETTER HALF",
    "half",
    "HALF",
]

for p in phrases:
    candidatos.append((f"phrase_{p[:20]}", p))
    candidatos.append((f"phrase_lower_{p[:20]}", p.lower().replace(" ", "")))

# Operaciones entre DFUNDSTOLIVE y Tramo 4 (CAMVDJLQTSGA)
dfunds = "DFUNDSTOLIVE"
camvd = "CAMVDJLQTSGA"

# Vigenère mod 26
v1 = "".join(i2a(a2i(dfunds[i]) - a2i(camvd[i])) for i in range(12))
v2 = "".join(i2a(a2i(camvd[i]) - a2i(dfunds[i])) for i in range(12))
add12 = "".join(i2a(a2i(dfunds[i]) + a2i(camvd[i])) for i in range(12))

candidatos.append(("dfunds_minus_camvd", v1))
candidatos.append(("camvd_minus_dfunds", v2))
candidatos.append(("dfunds_plus_camvd", add12))

# Clave DESK sobre DFUNDSTOLIVE y CAMVDJLQTSGA
desk12 = "DESKDESKDESK"
candidatos.append(("dfunds_desk", "".join(i2a(a2i(dfunds[i]) - a2i(desk12[i])) for i in range(12))))
candidatos.append(("camvd_desk", "".join(i2a(a2i(camvd[i]) - a2i(desk12[i])) for i in range(12))))

# Clave HALF / LUCY sobre CAMVDJLQTSGA
half12 = "HALFHALFHALF"
lucy12 = "LUCYLUCYLUCY"
candidatos.append(("camvd_half", "".join(i2a(a2i(camvd[i]) - a2i(half12[i])) for i in range(12))))
candidatos.append(("camvd_lucy", "".join(i2a(a2i(camvd[i]) - a2i(lucy12[i])) for i in range(12))))

# Los 6 símbolos finales de dbbi: 'eeeabe'
candidatos.append(("dbbi_eeeabe", "eeeabe"))
candidatos.append(("dbbi_eeeabe_upper", "EEEABE"))
candidatos.append(("dbbi_last12", "ffgigbeeeabe"))

# SHA-256 de todas las combinaciones
for name, val in list(candidatos):
    h = hashlib.sha256(val.encode("ascii")).hexdigest()
    candidatos.append((f"sha256_{name}", h))

print(f"Total candidatos evaluados en Exp 692: {len(candidatos)}")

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

print(f"\nResultados Exp 692:")
print(f"Operaciones AES evaluadas: {ops_aes}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad encontrados: {len(hits)}")
