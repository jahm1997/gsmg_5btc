"""
Exp 678b: Ensamblaje Cósmico - Los 24 Primos como 'yellowblueprimes' y Combinaciones de la Sopa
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
    soup_blocks = json.load(f)

# Variables conocidas de la sopa
abba1 = "matrixsumlist"
abba2 = "enter"  # o "\n"
agda = "lastwordsbeforearchichoice"
cfob = "thispassword"

# Las 24 letras primas
up_blue = "SGKPKF"
up_yellow = "ALBEDS"  # anagrama BLADES
low_blue = "hebfebbeb"
low_yellow = "eeg"

# Variantes de yellowblueprimes
ybp_variants = [
    ("ybp_up_low", up_blue + up_yellow + low_blue + low_yellow),
    ("ybp_blades_sgkpkf", "BLADES" + up_blue + low_blue + low_yellow),
    ("ybp_spiral24", "beeFAShbgSKGebDPeeEKeLfB"),
    ("ybp_blue15", "beeFShbKGebPeKf"),
    ("ybp_yellow9", "AgSDeEeLB"),
    ("ybp_upper12", "SGKPKFALBEDS"),
    ("ybp_upper12_blades", "BLADESSGKPKF"),
    ("ybp_lower12", "hebfebbebeeg"),
    ("ybp_12_cross_diff", "".join(chr((ord(a.lower()) - ord(b.lower())) % 26 + ord('a')) for a, b in zip("SGKPKFALBEDS", "hebfebbebeeg"))),
]

# Variantes de yinyang (104 primos de faed)
# En faed, hay 104 primos
faed = soup_blocks["faed"]
primes_570 = []
# Sieve up to 570
is_prime = [True] * 571
is_prime[0] = is_prime[1] = False
for p in range(2, int(570**0.5) + 1):
    if is_prime[p]:
        for multiple in range(p*p, 571, p):
            is_prime[multiple] = False

faed_104_primes = "".join(faed[p] for p in range(len(faed)) if is_prime[p])
assert len(faed_104_primes) == 104, f"Expected 104, got {len(faed_104_primes)}"

yinyang_variants = [
    ("yy_104_raw", faed_104_primes),
    ("yy_104_sha256", hashlib.sha256(faed_104_primes.encode("ascii")).hexdigest()),
    ("yy_word", "yinyang"),
    ("yy_name", "YIN_YANG"),
]

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()

# Generar recetas completas:
# Estructuras de la receta cósmica:
# 1. Concatenación de variables
# 2. SHA256 encadenado: sha256(var1 + var2 + ...)
# 3. KDF de pares: (agda + cfob), (agda + cfob + ybp), (agda + cfob + ybp + yinyang)
# 4. Inclusión de Hal Finney y Fran Finney

candidatos = []

for ybp_name, ybp_val in ybp_variants:
    candidatos.append((f"ybp_only_{ybp_name}", ybp_val))
    # Pares con cfob y agda
    candidatos.append((f"cfob_ybp_{ybp_name}", cfob + ybp_val))
    candidatos.append((f"agda_cfob_ybp_{ybp_name}", agda + cfob + ybp_val))
    candidatos.append((f"msl_ybp_{ybp_name}", abba1 + ybp_val))
    candidatos.append((f"hal_ybp_{ybp_name}", "halfinney" + ybp_val))
    candidatos.append((f"fran_ybp_{ybp_name}", "franfinney" + ybp_val))
    candidatos.append((f"feed_ybp_{ybp_name}", "feed" + ybp_val))

for yy_name, yy_val in yinyang_variants:
    candidatos.append((f"yy_only_{yy_name}", yy_val))
    candidatos.append((f"cfob_yy_{yy_name}", cfob + yy_val))
    candidatos.append((f"agda_cfob_yy_{yy_name}", agda + cfob + yy_val))

# Receta de los 6 componentes
for ybp_name, ybp_val in ybp_variants[:3]:
    for yy_name, yy_val in yinyang_variants[:2]:
        recipe1 = f"{abba1}{agda}{cfob}{ybp_val}{yy_val}"
        recipe2 = f"{agda}{cfob}{ybp_val}{yy_val}{abba1}"
        recipe3 = f"{cfob}{agda}{ybp_val}{yy_val}"
        candidatos.append((f"rec1_{ybp_name}_{yy_name}", recipe1))
        candidatos.append((f"rec2_{ybp_name}_{yy_name}", recipe2))
        candidatos.append((f"rec3_{ybp_name}_{yy_name}", recipe3))

print(f"Total candidatos de receta generados: {len(candidatos)}")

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

print(f"Operaciones AES evaluadas: {ops}")
print(f"Hits de calidad encontrados: {len(hits)}")
for h in hits:
    print("HIT:", h)
