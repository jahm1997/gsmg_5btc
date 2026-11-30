# -*- coding: utf-8 -*-
"""
Paso 4.10: El Acoplamiento Bijectivo 436 ⟷ 436 (faed Tokens vs p32_trail Bytes)
y el Criptoanálisis del "Sad Board" de 14 Columnas
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert de biyección exacta: len(p32_trail) == 436 y len(tokens_436) == 436 -> OK
  - Assert de anatomía de p32_trail (VIC149, chess_prose, b64_128 == ct_p32_trailing.txt) -> OK
  - Assert de dimensiones del "Sad Board": 2 filas x 14 columnas = 28 caracteres VIC -> OK
"""

import os
import sys
import json
import base64
import hashlib
from collections import Counter
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

# 1. Cargar candados
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

# Extraer p32_trail de Phase 3.2
res_p32 = evaluar_candidato_aes(
    ct_p32_full,
    hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"),
    md="sha256"
)
assert res_p32 is not None and res_p32.get("racha") == 447
pt_p32 = res_p32["pt"]
p32_trail = pt_p32[1986:]
assert len(p32_trail) == 436

# Anatomía de p32_trail
vic149 = p32_trail[4:153].decode("ascii")
chess_prose = p32_trail[157:302].decode("ascii")
b64_128 = p32_trail[306:370] + p32_trail[372:436]
with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_b64 = b"".join(f.read().split())
assert b64_128 == ct_p32_b64
assert len(b64_128) == 128

# Cargar faed y tokenizar
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques = json.load(f)

faed = bloques["faed"]
assert len(faed) == 570

tokens_436 = []
idx = 0
while idx < len(faed):
    ch = faed[idx]
    if ch in ('g', 'i'):
        tokens_436.append(faed[idx:idx+2])
        idx += 2
    else:
        tokens_436.append(ch)
        idx += 1

assert len(tokens_436) == 436
unique_tokens = sorted(list(set(tokens_436)))
assert len(unique_tokens) == 25

# 2. El "Sad Board" de 14 Columnas
# "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."
# Ancho 14 (idéntico al tablero Génesis 14x14)
# Alfabeto VIC 28:
row0_sad = "FUBCDORA.LETHI"
row1_sad = "NGKYMVPS.JQZXW"
assert len(row0_sad) == 14
assert len(row1_sad) == 14
sad_board_28 = row0_sad + row1_sad
assert len(sad_board_28) == 28

# 3. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 verificado -> racha={res_p2['racha']} ASCII")
print(f"  [CONTROL 2] Phase 3.2 verificado -> racha={res_p32['racha']} ASCII")
print(f"  [CONTROL 3] Biyección exacta 436 ⟷ 436 verificada: len(p32_trail) = {len(p32_trail)}, len(tokens_436) = {len(tokens_436)}")
print(f"  [CONTROL 4] Anatomía de p32_trail (436B) verificada: VIC149 (149B), chess_prose (145B), b64 (128B == ct_p32_trailing)")
print(f"  [CONTROL 5] Sad Board 2x14 (28 chars VIC) verificado: Row0='{row0_sad}', Row1='{row1_sad}'")

# 4. Encodings Numéricos de los 436 Tokens de faed
# Mapa por orden alfabético de tokens (0..24)
m_alpha = {t: i for i, t in enumerate(unique_tokens)}
# Mapa por orden de frecuencia (0..24)
cnt_toks = Counter(tokens_436)
sorted_freq = [t for t, _ in cnt_toks.most_common()]
m_freq = {t: i for i, t in enumerate(sorted_freq)}

# Sumas base 9 de los caracteres del token
# 'a'->1 .. 'i'->9
def token_sum_19(t):
    return sum(ord(c) - ord('a') + 1 for c in t)

# 'a'->0 .. 'i'->8
def token_sum_08(t):
    return sum(ord(c) - ord('a') for c in t)

# Valores concatenados de dígitos
def token_concat_19(t):
    return int("".join(str(ord(c) - ord('a') + 1) for c in t))

token_encodings = {
    "alpha_idx_0_24": [m_alpha[t] for t in tokens_436],
    "freq_idx_0_24": [m_freq[t] for t in tokens_436],
    "sum_19": [token_sum_19(t) for t in tokens_436],
    "sum_08": [token_sum_08(t) for t in tokens_436],
    "sum_mod9_19": [((token_sum_19(t) - 1) % 9) + 1 for t in tokens_436],
    "concat_19": [token_concat_19(t) for t in tokens_436],
}

print(f"\nEncodings de los 436 tokens preparados: {list(token_encodings.keys())}")

# 5. Generación de Candidatos de Contraseña
candidate_passphrases = set()

def add_cand(cand):
    if not cand:
        return
    if isinstance(cand, str):
        b = cand.encode("utf-8")
    else:
        b = cand
    if len(b) > 0:
        candidate_passphrases.add(b)

# 5.1 Acoplamiento Aritmético y Modular entre p32_trail (436B) y faed Tokens (436)
print("\n" + "=" * 80)
print("2. ACOPLAMIENTO BIYECTIVO Y MODULACIÓN DE SEÑAL")
print("=" * 80)

for enc_name, vals in token_encodings.items():
    # A. Modulación de letras en p32_trail (adición y sustracción mod 26)
    shifted_add = []
    shifted_sub = []
    xor_bytes = []
    sub256_bytes = []
    add256_bytes = []
    
    for b, v in zip(p32_trail, vals):
        # Letras ASCII
        if 65 <= b <= 90: # Mayúsculas
            shifted_add.append(chr(65 + (b - 65 + v) % 26))
            shifted_sub.append(chr(65 + (b - 65 - v) % 26))
        elif 97 <= b <= 122: # Minúsculas
            shifted_add.append(chr(97 + (b - 97 + v) % 26))
            shifted_sub.append(chr(97 + (b - 97 - v) % 26))
        else:
            shifted_add.append(chr(b))
            shifted_sub.append(chr(b))
        
        # Bytes crudos mod 256 y XOR
        xor_bytes.append(b ^ (v % 256))
        sub256_bytes.append((b - v) % 256)
        add256_bytes.append((b + v) % 256)
    
    str_add = "".join(shifted_add)
    str_sub = "".join(shifted_sub)
    bs_xor = bytes(xor_bytes)
    bs_sub = bytes(sub256_bytes)
    bs_add = bytes(add256_bytes)
    
    # Extraer slices significativos (VIC149, chess_prose, b64_128)
    for s_name, text in [(f"{enc_name}_add", str_add), (f"{enc_name}_sub", str_sub)]:
        vic_part = text[4:153]
        chess_part = text[157:302]
        b64_part = text[306:370] + text[372:436]
        
        for part in [vic_part, chess_part, b64_part]:
            add_cand(part)
            add_cand(part.lower())
            add_cand(part.strip())
            add_cand(part.strip().lower())
            # Hashes
            add_cand(hashlib.sha256(part.encode("utf-8")).hexdigest())
            add_cand(hashlib.sha256(part.strip().encode("utf-8")).hexdigest())
            add_cand(hashlib.sha256(part.strip().lower().encode("utf-8")).hexdigest())
            add_cand(hashlib.sha256(part.encode("utf-8")).digest())
    
    # Bytes crudos
    for b_name, bs in [(f"{enc_name}_xor", bs_xor), (f"{enc_name}_sub256", bs_sub), (f"{enc_name}_add256", bs_add)]:
        # Slices de 32B, 64B y 128B
        add_cand(bs[4:36])
        add_cand(bs[4:68])
        add_cand(bs[157:189])
        add_cand(bs[306:338])
        add_cand(bs[306:370])
        add_cand(bs[372:404])
        add_cand(bs[372:436])
        add_cand(hashlib.sha256(bs).hexdigest())
        add_cand(hashlib.sha256(bs).digest())

# 5.2 Transposiciones y Proyecciones en el "Sad Board" (Ancho 14)
# El tablero Génesis mide 14 de ancho; chess_prose declara ancho 14.
def transpose_cols_14(seq):
    rows = (len(seq) + 13) // 14
    cols = []
    for c in range(14):
        for r in range(rows):
            idx = r * 14 + c
            if idx < len(seq):
                cols.append(seq[idx])
    return cols

# Proyectar p32_trail y faed tokens en columnas de 14
p32_cols_14 = bytes(transpose_cols_14(p32_trail))
faed_cols_14 = transpose_cols_14(tokens_436)

# Permutación por las sumas de fila del Génesis: [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
msl_rows_14 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
msl_order_14 = sorted(range(14), key=lambda i: (msl_rows_14[i], i))

def perm_by_cols_14(seq, order):
    rows = (len(seq) + 13) // 14
    out = []
    for c in order:
        for r in range(rows):
            idx = r * 14 + c
            if idx < len(seq):
                out.append(seq[idx])
    return out

p32_msl_cols = bytes(perm_by_cols_14(p32_trail, msl_order_14))
faed_msl_cols = perm_by_cols_14(tokens_436, msl_order_14)

# Agregar derivados del Sad Board
for p_label, p_buf in [("p32_cols14", p32_cols_14), ("p32_msl_cols14", p32_msl_cols)]:
    for off in range(0, len(p_buf) - 31, 16):
        add_cand(p_buf[off : off + 32])
        add_cand(p_buf[off : off + 64])
        add_cand(hashlib.sha256(p_buf[off : off + 32]).hexdigest())
        add_cand(hashlib.sha256(p_buf[off : off + 64]).hexdigest())

# 5.3 Frases de Salvación y Unión Cósmica con yinyang
ybp = "479484"
msl = "6108766549978798108108736759668"
lw = "ciaobellao"

# Cruces con términos de ajedrez y piezas del Sad Board
sad_terms = [
    "fubcd", "oracle", "fubcdking", "oraclequeen", "fubcdkingoraclequeen",
    "thingky", "thingkymvps", "mvps", "sadboard", "aswideasthefirstoneseen",
    "raisingthestakes", "royalfork", "knightfork", "kingandqueen", "queenandking"
]

for t in sad_terms:
    add_cand(t)
    add_cand(t.upper())
    add_cand(hashlib.sha256(t.encode("utf-8")).hexdigest())
    add_cand(hashlib.sha256(t.upper().encode("utf-8")).hexdigest())
    for sep in ["", " ", "_"]:
        cosmic_t = f"{ybp}{sep}{msl}{sep}{lw}{sep}{t}"
        add_cand(cosmic_t)
        add_cand(hashlib.sha256(cosmic_t.encode("utf-8")).hexdigest())

print(f"Total candidatos únicos generados para Paso 4.10: {len(candidate_passphrases)}")

# 6. Evaluación Criptográfica Determinista sobre los 3 Candados y SECP256K1
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

total_evals = 0
secp_hits = []
hits_salph = []
hits_p32 = []
hits_cosmic = []

for cand in candidate_passphrases:
    # 6.1 Evaluación SECP256K1 si len >= 32
    if len(cand) >= 32:
        ok1, w1 = check_secp256k1_privkey(cand[:32])
        if ok1:
            secp_hits.append((str(cand[:32]), w1))
            print(f"\n🔥🔥🔥 ¡SECP256K1 HIT DIRECTO! Wallet: {w1} | Cand: {cand[:32]}")
        
        sha_b = hashlib.sha256(cand).digest()
        ok2, w2 = check_secp256k1_privkey(sha_b)
        if ok2:
            secp_hits.append((sha_b.hex(), w2))
            print(f"\n🔥🔥🔥 ¡SECP256K1 HIT POR SHA-256! Wallet: {w2} | Hash: {sha_b.hex()}")

    # 6.2 Evaluación en Candados OpenSSL AES-256-CBC
    for md in ["sha256", "md5"]:
        # Candado 1: ct_salphaseion.txt
        total_evals += 1
        res1 = evaluar_candidato_aes(ct_salph, cand, md=md)
        if res1 is not None and res1.get("legible"):
            hits_salph.append((cand.hex() if isinstance(cand, bytes) else str(cand), md, res1))
            print(f"\n🔥🔥🔥 ¡JACKPOT AES EN ct_salphaseion.txt! md={md} | Plaintext: {res1['pt']}")

        # Candado 2: ct_p32_trailing.txt
        total_evals += 1
        res2 = evaluar_candidato_aes(ct_p32, cand, md=md)
        if res2 is not None and res2.get("legible"):
            hits_p32.append((cand.hex() if isinstance(cand, bytes) else str(cand), md, res2))
            print(f"\n🔥🔥🔥 ¡JACKPOT AES EN ct_p32_trailing.txt! md={md} | Plaintext: {res2['pt']}")

        # Candado 3: ct_cosmic.txt
        total_evals += 1
        res3 = evaluar_candidato_aes(ct_cosmic, cand, md=md)
        if res3 is not None and res3.get("legible"):
            hits_cosmic.append((cand.hex() if isinstance(cand, bytes) else str(cand), md, res3))
            print(f"\n🔥🔥🔥 ¡JACKPOT AES EN ct_cosmic.txt! md={md} | Plaintext: {res3['pt']}")

print("\n" + "=" * 80)
print("RESUMEN DE RESULTADOS — PASO 4.10")
print("=" * 80)
print(f"Total candidatos de contraseña únicos: {len(candidate_passphrases)}")
print(f"Total evaluaciones criptográficas AES ejecutadas: {total_evals}")
print(f"Aciertos directos SECP256K1: {len(secp_hits)}")
print(f"Aciertos en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Aciertos en ct_p32_trailing.txt: {len(hits_p32)}")
print(f"Aciertos en ct_cosmic.txt: {len(hits_cosmic)}")

# 7. Persistencia de Resultados
output_data = {
    "paso": "4.10",
    "descripcion": "Acoplamiento Bijectivo 436 ⟷ 436 (faed Tokens vs p32_trail Bytes) y Criptoanálisis del Sad Board de 14 Columnas",
    "total_candidatos": len(candidate_passphrases),
    "total_evaluaciones": total_evals,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "muestras_candidatos": [str(c)[:60] for c in list(candidate_passphrases)[:30]],
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salph,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic
}

with open(BASE_DIR / "paso_4_10_results.json", "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados persistidos exitosamente en {BASE_DIR / 'paso_4_10_results.json'}")
