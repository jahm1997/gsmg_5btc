"""
Exp 689: Acoplamiento Biyectivo entre Anclas Diagonales (2,2)='B' y (7,7)='A': Proyección EPRIVATE vs DESK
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

eprivate = "EPRIVATE"
desk = "DESK"
desk8 = "DESKDESK"
youwon = "YOUWON"
seg0 = "CPKWGBNA"
seg3 = "YDESKUOB"
eyalso = "EYALSO"
cbedci = "CBEDCI"
gebebbge = "GEBEBBGE"

# 1. Sustracciones entre EPRIVATE y DESK
candidatos.append(("eprivate_minus_desk", "".join(i2a(a2i(eprivate[i]) - a2i(desk8[i])) for i in range(8))))
candidatos.append(("desk_minus_eprivate", "".join(i2a(a2i(desk8[i]) - a2i(eprivate[i])) for i in range(8))))
candidatos.append(("eprivate_plus_desk", "".join(i2a(a2i(eprivate[i]) + a2i(desk8[i])) for i in range(8))))

# 2. Con YOUWON
candidatos.append(("eprivate_minus_youwon", "".join(i2a(a2i(eprivate[i]) - a2i(youwon[i % 6])) for i in range(8))))
candidatos.append(("youwon_minus_eprivate", "".join(i2a(a2i(youwon[i % 6]) - a2i(eprivate[i])) for i in range(8))))

# 3. Interacción cruzada entre los dos bloques de dbbi (gebebbge de Col 2 vs cbedci de Col 7)
# gebebbge (8 chars) y cbedcibf (8 chars de Fila 5 de dbbi)
candidatos.append(("dbbi_col2_col7_sub", "".join(i2a(a2i(gebebbge[i]) - a2i("CBEDCIBF"[i])) for i in range(8))))
candidatos.append(("dbbi_col7_col2_sub", "".join(i2a(a2i("CBEDCIBF"[i]) - a2i(gebebbge[i])) for i in range(8))))

# 4. Fusión de los dos anclas (2,2)='B' y (7,7)='A'
candidatos.append(("anchor_BA", "BA"))
candidatos.append(("anchor_BA_eprivate_desk", "BAEPRIVATEDESK"))
candidatos.append(("eprivate_desk", "EPRIVATEDESK"))
candidatos.append(("private_desk", "PRIVATEDESK"))
candidatos.append(("private_keys_desk", "PRIVATEKEYSDESK"))

# 5. La columna 13 vertical: 'EGDAHO' (que contiene AGDA)
candidatos.append(("col13_vertical", "EGDAHO"))
candidatos.append(("col13_vertical_rev", "OHADGE"))
candidatos.append(("col13_agda_ho", "AGDAHO"))

# SHA-256 de todas las combinaciones
for name, val in list(candidatos):
    h = hashlib.sha256(val.encode("ascii")).hexdigest()
    candidatos.append((f"sha256_{name}", h))

print(f"Total candidatos evaluados en Exp 689: {len(candidatos)}")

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

print(f"\nResultados Exp 689:")
print(f"Operaciones AES evaluadas: {ops_aes}")
print(f"Verificaciones SECP256K1: {secp_checks}")
print(f"Hits de calidad encontrados: {len(hits)}")
