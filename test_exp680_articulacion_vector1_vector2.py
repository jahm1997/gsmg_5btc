"""
Exp 680: Articulacion del Tablero Geometrico 14x14 (Vector 1) con la Sopa SalPhaseIon (Vector 2)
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

# Cargar Sopa
with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    soup = json.load(f)

dbbi = soup["dbbi"]
faed = soup["faed"]

# Cadenas canónicas del Vector 1 (Geometría 14x14)
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DIAG_VIC = "FUBCDORA.LETHI"

# Beaufort s0 canónica del Tablero 14x14
s0 = "VOZIJBDTIQBRGVEOMZNBCYOUWONXCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
assert "YOUWON" in s0
assert "DESK" in s0
tail64 = s0[27:]
middle44 = s0[27:71]

print("Vector 1 s0:", s0[:35], "...")
print("Vector 1 middle44:", middle44)
print("Vector 1 tail64 len:", len(tail64))

# Cadenas canónicas del Vector 2 (Sopa)
abba1 = "matrixsumlist"
agda = "lastwordsbeforearchichoice"
cfob = "thispassword"

# Tokenización de faed (436 tokens)
tokens_faed = []
idx = 0
while idx < len(faed):
    if faed[idx] in ('g', 'i'):
        tokens_faed.append(faed[idx:idx+2])
        idx += 2
    else:
        tokens_faed.append(faed[idx])
        idx += 1

assert len(tokens_faed) == 436, f"Expected 436 tokens, got {len(tokens_faed)}"
print("Vector 2 faed tokens:", len(tokens_faed))

# -------------------------------------------------------------
# 1. CONTROLES POSITIVOS PREVIOS
# -------------------------------------------------------------
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p2, h_p2, md="sha256")["racha"] >= 600

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p32, h_p32, md="sha256")["racha"] >= 400
print("Controles Fase 2 y Fase 3.2: PASS 100%")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()

# -------------------------------------------------------------
# 2. GENERADOR DE ARTICULACIÓN VECTOR 1 <-> VECTOR 2
# -------------------------------------------------------------
candidatos = []

# Vía 1: Acoplamiento de las colas y palabras clave
# s0 (YOUWON...DESK) articulado con los componentes de la sopa
for v2_comp in [abba1, agda, cfob, "enter", "shabef", "shabefanstoo"]:
    candidatos.append((f"s0_plus_{v2_comp}", s0 + v2_comp))
    candidatos.append((f"{v2_comp}_plus_s0", v2_comp + s0))
    candidatos.append((f"tail64_plus_{v2_comp}", tail64 + v2_comp))
    candidatos.append((f"{v2_comp}_plus_tail64", v2_comp + tail64))
    candidatos.append((f"middle44_plus_{v2_comp}", middle44 + v2_comp))
    candidatos.append((f"{v2_comp}_plus_middle44", v2_comp + middle44))

# Vía 2: Straddling Checkerboard de faed decodificado con las claves de Vector 1
# Las 25 celdas del Straddling Checkerboard:
# 7 directos: a, b, c, d, e, f, h
# 9 en 'g': ga, gb, gc, gd, ge, gf, gg, gh, gi
# 9 en 'i': ia, ib, ic, id, ie, if, ig, ih, ii
token_order = ['a', 'b', 'c', 'd', 'e', 'f', 'h'] + \
              ['ga', 'gb', 'gc', 'gd', 'ge', 'gf', 'gg', 'gh', 'gi'] + \
              ['ia', 'ib', 'ic', 'id', 'ie', 'if', 'ig', 'ih', 'ii']

# Mapeos alfabéticos de 25 letras (A..Z sin J)
# Claves candidatas: FUBCDORA.LETHI, CAUSALITY, YOUWON, DESK
def build_polybius_alphabet(keyphrase):
    clean_key = []
    seen = set()
    for ch in keyphrase.upper():
        if ch.isalpha() and ch != 'J' and ch not in seen:
            seen.add(ch)
            clean_key.append(ch)
    for ch in "ABCDEFGHIKLMNOPQRSTUVWXYZ":
        if ch not in seen:
            seen.add(ch)
            clean_key.append(ch)
    return clean_key

polybius_keys = [
    "FUBCDORALETHI",
    "CAUSALITY",
    "YOUWON",
    "DESK",
    "YELLOWBLUE",
    "MATRIXSUMLIST",
    "HALFINNEY",
    "FRANFINNEY",
    "FEED",
    "BEF"
]

for pkey in polybius_keys:
    alpha25 = build_polybius_alphabet(pkey)
    token_to_char = {tok: alpha25[i] for i, tok in enumerate(token_order)}
    decoded_faed = "".join(token_to_char[tok] for tok in tokens_faed)
    candidatos.append((f"faed_poly_{pkey}_raw", decoded_faed))
    candidatos.append((f"faed_poly_{pkey}_sha256", hashlib.sha256(decoded_faed.encode("ascii")).hexdigest()))
    
    # Evaluar si decoded_faed contiene palabras en inglés
    # o si sus primeros 64 caracteres son un candidato KDF
    candidatos.append((f"faed_poly_{pkey}_head64", decoded_faed[:64]))
    candidatos.append((f"faed_poly_{pkey}_tail64", decoded_faed[-64:]))

# Vía 3: El operador shabef como KDF encadenado
# shabef(ans) = sha256(ans)
# ans probados: tail64, middle44, decoded_faed, s0
for name, val in [("tail64", tail64), ("middle44", middle44), ("s0", s0)]:
    h1 = hashlib.sha256(val.encode("ascii")).hexdigest()
    h2 = hashlib.sha256(h1.encode("ascii")).hexdigest()
    candidatos.append((f"sha_{name}", h1))
    candidatos.append((f"double_sha_{name}", h2))
    candidatos.append((f"sha_{name}_raw", hashlib.sha256(val.encode("ascii")).digest()))

# Vía 4: Interacción modular de middle44 (44 chars blancos) con faed
# Primeros 44 tokens de faed modulados con middle44
head44_tokens = tokens_faed[:44]
# Probar resta modular sobre tokens directos
print(f"Total candidatos de articulación generados: {len(candidatos)}")

# -------------------------------------------------------------
# 3. EVALUACIÓN FORENSE SOBRE CANDADOS REALES
# -------------------------------------------------------------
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

print(f"\nOperaciones AES reales evaluadas: {ops}")
print(f"Hits de calidad encontrados: {len(hits)}")
for h in hits:
    print("HIT:", h)
