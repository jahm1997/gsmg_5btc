"""
Exp 678: Idea 3 - Convergencia Profunda de los 24 Primos y los 7 Puntos Fijos de Identidad
en el Tablero Unificado 14x14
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
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
DIAG_VIC = "FUBCDORA.LETHI"

# Construir matriz 14x14
grid = [['' for _ in range(14)] for _ in range(14)]
for i in range(14):
    grid[i][i] = DIAG_VIC[i]
idx = 0
for r in range(13):
    for c in range(r + 1, 14):
        grid[r][c] = M91[idx]
        idx += 1
idx = 0
for c in range(13):
    for r in range(c + 1, 14):
        grid[r][c] = DBBI[idx]
        idx += 1

# 24 Primos
UP_BLUE = [(0, 5), (1, 2), (1, 10), (2, 7), (3, 4), (8, 13)]
UP_YELLOW = [(0, 13), (4, 9), (5, 6), (5, 10), (6, 11), (7, 12)]
LOW_BLUE = [(4, 1), (6, 3), (7, 0), (8, 5), (9, 2), (11, 8), (12, 1), (13, 2), (13, 10)]
LOW_YELLOW = [(9, 6), (10, 7), (12, 9)]

ALL_PRIMES = set(UP_BLUE + UP_YELLOW + LOW_BLUE + LOW_YELLOW)

# 7 Puntos Fijos
FIXED_POINTS = [
    ((2, 13), (13, 2)),
    ((4, 7), (7, 4)),
    ((4, 10), (10, 4)),
    ((4, 13), (13, 4)),
    ((5, 6), (6, 5)),
    ((8, 13), (13, 8)),
    ((12, 13), (13, 12))
]

print(f"Total primes: {len(ALL_PRIMES)} (Expected 24)")

# Intersección Primos y Puntos Fijos
prime_fixed = []
for (r1, c1), (r2, c2) in FIXED_POINTS:
    p1 = (r1, c1) in ALL_PRIMES
    p2 = (r2, c2) in ALL_PRIMES
    prime_fixed.append(((r1, c1), (r2, c2), grid[r1][c1], grid[r2][c2], p1, p2))

print("\n--- Intersección Primos y Puntos Fijos ---")
for r in prime_fixed:
    print(r)

# Controles positivos
p2_path = BASE_DIR / "ct_phase2.txt"
ct_p2 = base64.b64decode(p2_path.read_text(encoding="utf-8").strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p2, h_p2, md="sha256")["racha"] >= 600

p32_path = BASE_DIR / "ct_phase32.txt"
ct_p32 = base64.b64decode(p32_path.read_text(encoding="utf-8").strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
assert evaluar_candidato_aes(ct_p32, h_p32, md="sha256")["racha"] >= 400
print("Controles Fase 2 y Fase 3.2: PASS")

ct_trail = (BASE_DIR / "ct_p32_trailing.txt").read_bytes()
ct_salph = (BASE_DIR / "ct_salphaseion.txt").read_bytes()

# Generación de candidatos Idea 3
candidatos = []

# 1. Los caracteres en las coordenadas primas con sus reflejos transpuestos
# Orden por fila
primes_sorted = sorted(list(ALL_PRIMES))
s_up = "".join(grid[r][c] for r, c in sorted(UP_BLUE + UP_YELLOW))
s_low = "".join(grid[r][c] for r, c in sorted(LOW_BLUE + LOW_YELLOW))
s_all_primes = "".join(grid[r][c] for r, c in primes_sorted)
s_transp_primes = "".join(grid[c][r] for r, c in primes_sorted)

candidatos.append(("primes_up", s_up))
candidatos.append(("primes_low", s_low))
candidatos.append(("primes_all", s_all_primes))
candidatos.append(("primes_transp", s_transp_primes))
candidatos.append(("primes_diff_beaufort", "".join(chr((ord(grid[c][r].lower()) - ord(grid[r][c].lower())) % 26 + ord('a')) for r, c in primes_sorted)))

# 2. Los puntos fijos convergentes con primos:
# B, F, E y sus combinaciones con Hal/Fran Finney
candidatos.append(("fixed_3primes", "BFE"))
candidatos.append(("fixed_3primes_full", "BEF"))
candidatos.append(("fixed_7all", "EHFDBFE"))
candidatos.append(("fixed_7distinct", "EHFD B"))
candidatos.append(("feed_hal", "FEEDHALFANDBETTERHALF"))
candidatos.append(("feed_funds", "FEEDNEEDFUNDSTOLIVE"))

# 3. La modulación de los 24 primos con la diagonal VIC
# Multiplicación o combinación con FUBCDORA.LETHI
diag_chars = [grid[i][i] for i in range(14)]
candidatos.append(("diag_vic", DIAG_VIC))
candidatos.append(("diag_vic_nopunct", "FUBCDORALETHI"))

# 4. Modulación con matrixsumlist (abba1)
# En Exp 676 vimos que abba1 separa en 48 y 56 bits
# Probemos las máscaras de primos
prime_mask = []
for r in range(14):
    for c in range(14):
        if (r, c) in ALL_PRIMES:
            prime_mask.append("1")
        else:
            prime_mask.append("0")
prime_mask_str = "".join(prime_mask)
candidatos.append(("prime_mask_196", prime_mask_str))

# Evaluación exhaustiva sobre ct_trail y ct_salph
ops = 0
hits = []
for desc, cand in candidatos:
    cand_bytes = cand.encode("utf-8") if isinstance(cand, str) else cand
    # Formatos: raw, sha256_hex, sha256_raw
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
