"""
Exp 685: La Revelación Concéntrica - 'border24' como 'yellowblueprimes' e 'inner25' en la Sopa SalPhaseIon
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
faed = soup["faed"]

# Matriz 7x7 P0 de dbbi
p0 = dbbi[:49]
grid7 = [list(p0[r*7:(r+1)*7]) for r in range(7)]

border_chars = []
for c in range(7): border_chars.append(grid7[0][c])
for r in range(1, 6): border_chars.append(grid7[r][6])
for c in range(6, -1, -1): border_chars.append(grid7[6][c])
for r in range(5, 0, -1): border_chars.append(grid7[r][0])
border24 = "".join(border_chars)

inner25_chars = []
for r in range(1, 6):
    for c in range(1, 6):
        inner25_chars.append(grid7[r][c])
inner25 = "".join(inner25_chars)

inner9_chars = []
for r in range(2, 5):
    for c in range(2, 5):
        inner9_chars.append(grid7[r][c])
inner9 = "".join(inner9_chars)

print(f"border24: {border24} (len {len(border24)})")
print(f"inner25 : {inner25} (len {len(inner25)})")
print(f"inner9  : {inner9} (len {len(inner9)})")

# Controles positivos
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p2, h_p2, md="sha256")["racha"] >= 600

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p32, h_p32, md="sha256")["racha"] >= 400
print("Controles Fase 2 y Fase 3.2: PASS 100%")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()

# Variables canónicas de la Sopa
abba1 = "matrixsumlist"
agda = "lastwordsbeforearchichoice"
cfob = "thispassword"
enter = "enter"

candidatos = []

# ==============================================================================
# HIPÓTESIS 1: border24 ES EXACTAMENTE 'yellowblueprimes' EN LA RECETA
# ==============================================================================
ybp = border24
candidatos.append(("ybp_is_border24", ybp))
candidatos.append(("ybp_border24_sha256", hashlib.sha256(ybp.encode("ascii")).hexdigest()))

# Receta con las 4 variables principales
# Orden 1: abba1 + agda + cfob + ybp
rec1 = f"{abba1}{agda}{cfob}{ybp}"
candidatos.append(("rec_msl_agda_cfob_border24", rec1))
candidatos.append(("rec_sha_msl_agda_cfob_border24", hashlib.sha256(rec1.encode("ascii")).hexdigest()))

# Orden 2: agda + cfob + ybp
rec2 = f"{agda}{cfob}{ybp}"
candidatos.append(("rec_agda_cfob_border24", rec2))
candidatos.append(("rec_sha_agda_cfob_border24", hashlib.sha256(rec2.encode("ascii")).hexdigest()))

# Orden 3: cfob + ybp + agda
rec3 = f"{cfob}{ybp}{agda}"
candidatos.append(("rec_cfob_border24_agda", rec3))

# Con enter intercalado
rec_enter = f"{agda}\n{cfob}\n{ybp}"
candidatos.append(("rec_enter_agda_cfob_border24", rec_enter))

# ==============================================================================
# HIPÓTESIS 2: inner25 ES EL TERCER INGREDIENTE O EL ORDENADOR DE FAED
# ==============================================================================
candidatos.append(("inner25_raw", inner25))
candidatos.append(("inner25_sha256", hashlib.sha256(inner25.encode("ascii")).hexdigest()))

# Combinación concéntrica: border24 + inner25 (las 49 letras en orden de capas)
concentric49 = border24 + inner25
candidatos.append(("concentric_49", concentric49))
candidatos.append(("concentric_49_sha256", hashlib.sha256(concentric49.encode("ascii")).hexdigest()))

# Y con el centro inner9
concentric_3layers = border24 + inner25 + inner9
candidatos.append(("concentric_3layers", concentric_3layers))

# Acoplado con la cola Beaufort (YOUWON...DESK)
middle44 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXY"
candidatos.append(("border24_plus_middle44", border24 + middle44))
candidatos.append(("middle44_plus_border24", middle44 + border24))
candidatos.append(("inner25_plus_middle44", inner25 + middle44))

# Con el comando de cierre: shabef(ans)
h_concentric = hashlib.sha256(concentric49.encode("ascii")).hexdigest()
candidatos.append(("shabef_concentric49", h_concentric))
candidatos.append(("double_shabef_concentric49", hashlib.sha256(h_concentric.encode("ascii")).hexdigest()))

# ==============================================================================
# EVALUACIÓN DE CANDIDATOS
# ==============================================================================
print(f"Total candidatos de receta concéntrica generados: {len(candidatos)}")

ops = 0
hits = []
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
                hits.append((desc, fname, md, "trailing", r1))
            r2 = evaluar_candidato_aes(ct_salph, fbytes, md=md)
            if r2 is not None and (r2.get("tipo") in ("ascii", "hex64", "wif") or r2.get("racha", 0) > 40):
                hits.append((desc, fname, md, "salphaseion", r2))

print(f"\nOperaciones AES evaluadas: {ops}")
print(f"Hits de calidad encontrados: {len(hits)}")
for h in hits:
    print("HIT:", h)
