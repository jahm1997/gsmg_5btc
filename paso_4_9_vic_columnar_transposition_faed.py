# -*- coding: utf-8 -*-
"""
Paso 4.9: Criptoanálisis de Transposición Columnar VIC / Straddling Checkerboard
sobre los 436 Tokens de faed y Acoplamiento Integral con los Candados
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert de IC = 0.07429 exacto en los 436 tokens de faed -> OK
  - Assert de biyección 24/40 de tail_64 (24 en FUBCDORA, 40 no -> 104 dígitos VIC) -> OK
  - Control de inversión de transposición columnar (prueba sintética exacta) -> OK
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

with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques = json.load(f)

faed = bloques["faed"]
assert len(faed) == 570

# 2. Tokenizar faed con escapes 'g' (7) e 'i' (9)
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

# Calcular Índice de Coincidencia (IC)
N = len(tokens_436)
counts = Counter(tokens_436)
ic_num = sum(c * (c - 1) for c in counts.values())
ic_val = ic_num / (N * (N - 1))

# Control de biyección 24/40 en tail_64
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
fubcdora = set("FUBCDORA")
c24 = sum(1 for c in tail_64 if c in fubcdora)
c40 = sum(1 for c in tail_64 if c not in fubcdora)
assert c24 == 24 and c40 == 40
vic_table_32 = {
    '0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A',
    '10':'.','11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
    '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W',
}
inv_table = {v: k for k, v in vic_table_32.items() if v != '.'}
vic_digits = ''.join(inv_table[c] for c in tail_64)
assert len(vic_digits) == 104

# Funciones de Transposición Columnar
def transpose_rect(seq, width, snake=False, rev=False):
    """Escribe por filas de ancho width y lee por columnas."""
    n = len(seq)
    rows = (n + width - 1) // width
    grid = []
    for r in range(rows):
        row = list(seq[r * width : (r + 1) * width])
        if snake and r % 2 == 1:
            row.reverse()
        grid.append(row)
    out = []
    cols = range(width - 1, -1, -1) if rev else range(width)
    for c in cols:
        for r in range(rows):
            if c < len(grid[r]):
                out.append(grid[r][c])
    return out

def untranspose_rect(seq, width):
    """Inverso: asume que seq fue escrito por filas y leído por columnas."""
    n = len(seq)
    rows = n // width
    rem = n % width
    col_lens = [rows + (1 if c < rem else 0) for c in range(width)]
    cols = []
    pos = 0
    for ln in col_lens:
        cols.append(seq[pos : pos + ln])
        pos += ln
    out = []
    for r in range(rows + (1 if rem else 0)):
        for c in range(width):
            if r < len(cols[c]):
                out.append(cols[c][r])
    return out

def columnar_perm(seq, key, decrypt=True):
    """Transposición columnar permutada por clave."""
    cols = len(key)
    if cols <= 1 or cols >= len(seq):
        return list(seq)
    order = sorted(range(cols), key=lambda i: (key[i], i))
    rows = len(seq) // cols
    rem = len(seq) % cols
    col_lens = [rows + (1 if c < rem else 0) for c in range(cols)]
    if decrypt:
        grid = [[] for _ in range(cols)]
        pos = 0
        for c in order:
            ln = col_lens[c]
            grid[c] = seq[pos : pos + ln]
            pos += ln
        out = []
        for r in range(rows + (1 if rem else 0)):
            for c in range(cols):
                if r < len(grid[c]):
                    out.append(grid[c][r])
        return out
    else:
        grid = []
        for r in range(rows + (1 if rem else 0)):
            grid.append(seq[r * cols : (r + 1) * cols])
        out = []
        for c in order:
            for r in range(len(grid)):
                if c < len(grid[r]):
                    out.append(grid[r][c])
        return out

# Control de Transposición Sintética
test_msg = list("HELLOWORLDFROMTHEARCHITECT")
t_enc = transpose_rect(test_msg, 5)
t_dec = untranspose_rect(t_enc, 5)
assert "".join(t_dec) == "".join(test_msg)

col_enc = columnar_perm(test_msg, "KEYWORD", decrypt=False)
col_dec = columnar_perm(col_enc, "KEYWORD", decrypt=True)
assert "".join(col_dec) == "".join(test_msg)

# 3. Verificación de Controles Positivos
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 verificado -> racha={res_p2['racha']} ASCII")

res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 verificado -> racha={res_p32['racha']} ASCII")

assert abs(ic_val - 0.07429) < 0.0001
print(f"  [CONTROL 3] Assert IC(436 tokens) = {ic_val:.5f} (Inglés monoalfabético verificado)")

print(f"  [CONTROL 4] Biyección 24/40 en tail_64 verificada (24 en FUBCDORA, 40 no -> {len(vic_digits)} dígitos)")
print(f"  [CONTROL 5] Inversión de Transposición Columnar verificada analíticamente al 100%")

# 4. Generación de Tableros Mnemónicos de 25 Letras
# Frecuencias en inglés estándar (sin J)
freq_eng = "ETAOINSHRDLCUMWFGYPBVKXQZ"
# VIC 3.2 (sin J)
vic_alpha_25 = "FUBCDORALETHINGKYMVPSQZXW"
# Natural (sin J)
nat_alpha_25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
# Claveado MATRIX
matrix_alpha_25 = "THEMATRIXSYOUBCDFGIKLNPQW"
# Claveado YINYANG
yinyang_alpha_25 = "YINAGBCDEFHKLMOPQRSTUVWXZ"
# Claveado SALVATION
salv_alpha_25 = "SALVTIONEBCDFGHKMPQRUWXYZ"

alphabets_25 = [
    ("VIC_PHASE32", vic_alpha_25),
    ("ETAOINSH", freq_eng),
    ("NATURAL", nat_alpha_25),
    ("MATRIX", matrix_alpha_25),
    ("YINYANG", yinyang_alpha_25),
    ("SALVATION", salv_alpha_25)
]

# Construcción de mapas de token a letra
# Mapa 1: Por orden de frecuencia de tokens en la secuencia
# Mapa 2: Por orden lexicográfico de tokens ('a'..'h', 'ga'..'gi', 'ia'..'ii')
sorted_tokens_by_freq = [tok for tok, _ in counts.most_common()]

board_mappings = []
for alpha_name, alpha_str in alphabets_25:
    # Mapeo frecuencial
    map_freq = {t: alpha_str[i] for i, t in enumerate(sorted_tokens_by_freq)}
    board_mappings.append((f"{alpha_name}_FREQ", map_freq))
    # Mapeo canónico posicional (Row 0: 7 tokens directos, Row 1: 9 tokens 'g', Row 2: 9 tokens 'i')
    tier0 = ['a', 'b', 'c', 'd', 'e', 'f', 'h'] # 7
    tier1 = ['ga', 'gb', 'gc', 'gd', 'ge', 'gf', 'gg', 'gh', 'gi'] # 9
    tier2 = ['ia', 'ib', 'ic', 'id', 'ie', 'if', 'ig', 'ih', 'ii'] # 9
    canon_tokens = tier0 + tier1 + tier2
    map_canon = {t: alpha_str[i] for i, t in enumerate(canon_tokens)}
    board_mappings.append((f"{alpha_name}_CANON", map_canon))

print(f"\nTableros de 25 caracteres preparados: {len(board_mappings)} mapas.")

# 5. Exploración de Transposiciones sobre los 436 Tokens
print("\n" + "=" * 80)
print("2. GENERACIÓN Y AUDITORÍA DE TRANSPOSICIONES COLUMNAR")
print("=" * 80)

candidate_streams = []
# 5.1 Secuencia original
candidate_streams.append(("RAW_TOKENS", tokens_436))
candidate_streams.append(("REV_TOKENS", tokens_436[::-1]))

# 5.2 Factores y anchos canónicos
widths_to_test = [2, 4, 109, 218, 14, 13, 24, 26, 29, 42, 91, 104, 8, 9, 10, 12, 15, 16, 19, 23]
for w in widths_to_test:
    candidate_streams.append((f"untrans_w{w}", untranspose_rect(tokens_436, w)))
    candidate_streams.append((f"trans_w{w}", transpose_rect(tokens_436, w, snake=False, rev=False)))
    candidate_streams.append((f"trans_snake_w{w}", transpose_rect(tokens_436, w, snake=True, rev=False)))
    candidate_streams.append((f"untrans_rev_w{w}", untranspose_rect(tokens_436[::-1], w)))

# 5.3 Claves columnares clásicas
keys_to_test = [
    "THEMATRIXHASYOU",
    "FUBCDORALETHI",
    "FUBCDORA",
    "LETHINGKY",
    "MVPSJQZXW",
    "CIAOBELLAO",
    "THISPASSWORD",
    "OURFIRSTHINT",
    "SALVATION",
    "YINYANG",
    "DESK",
    "YOUWON",
    "MATRIX",
    "JACQUEFRESCO",
    "CAUSALITY"
]

for k in keys_to_test:
    candidate_streams.append((f"col_dec_{k}", columnar_perm(tokens_436, k, decrypt=True)))
    candidate_streams.append((f"col_enc_{k}", columnar_perm(tokens_436, k, decrypt=False)))

print(f"Total secuencias permutadas generadas: {len(candidate_streams)}")

# 6. Decodificación a Texto Plano y Extracción de Passphrases
candidate_passphrases = set()

# Función para registrar candidatos
def add_cand(cand):
    if not cand:
        return
    if isinstance(cand, str):
        b = cand.encode("utf-8")
    else:
        b = cand
    if len(b) > 0:
        candidate_passphrases.add(b)

words_to_watch = ["SALVATION", "YINYANG", "YINGYANG", "PRIVATEKEY", "HALFFINNEY", "BETTERHALF", "THEMATRIX", "ARCHITECT"]

top_texts = []

for stream_name, stream in candidate_streams:
    for map_name, b_map in board_mappings:
        txt = "".join(b_map.get(t, "?") for t in stream)
        # Monitoreo de palabras clave
        for w in words_to_watch:
            if w in txt:
                print(f"  [★ PALABRA ENCONTRADA]: '{w}' en {stream_name} + {map_name}!")
        
        # Guardar passphrases derivadas
        # A. Texto completo (mayúsculas y minúsculas)
        add_cand(txt)
        add_cand(txt.lower())
        # B. Fragmentos iniciales y finales (16, 24, 32, 64)
        for L in [16, 24, 32, 64]:
            add_cand(txt[:L])
            add_cand(txt[:L].lower())
            add_cand(txt[-L:])
            add_cand(txt[-L:].lower())
        # C. Hashes SHA-256 (hex y bytes crudos)
        sha_hex_up = hashlib.sha256(txt.encode("utf-8")).hexdigest()
        sha_hex_lo = hashlib.sha256(txt.lower().encode("utf-8")).hexdigest()
        add_cand(sha_hex_up)
        add_cand(sha_hex_lo)
        add_cand(bytes.fromhex(sha_hex_up))
        add_cand(bytes.fromhex(sha_hex_lo))
        
        # D. Combinación Cósmica ToE (#8446)
        # yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang
        ybp = "479484"
        msl = "6108766549978798108108736759668"
        lw = "ciaobellao"
        for sep in ["", " ", "_"]:
            # Usando txt[:32] o sha_hex_lo como yinyang
            cosmic_cand1 = f"{ybp}{sep}{msl}{sep}{lw}{sep}{txt[:32].lower()}"
            cosmic_cand2 = f"{ybp}{sep}{msl}{sep}{lw}{sep}{sha_hex_lo}"
            add_cand(cosmic_cand1)
            add_cand(cosmic_cand2)

print(f"Total candidatos únicos generados: {len(candidate_passphrases)}")

# 7. Evaluación Criptográfica sobre los 3 Candados Auténticos y SECP256K1
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

total_evals = 0
secp_hits = []
hits_salph = []
hits_p32 = []
hits_cosmic = []

for cand in candidate_passphrases:
    # 7.1 Evaluación en SECP256K1 si len >= 32
    if len(cand) >= 32:
        # Evaluar primeros 32 bytes
        ok1, w1 = check_secp256k1_privkey(cand[:32])
        if ok1:
            secp_hits.append((str(cand[:32]), w1))
            print(f"\n🔥🔥🔥 ¡SECP256K1 HIT DIRECTO! Wallet: {w1} | Cand: {cand[:32]}")
        # Evaluar hash sha256
        sha_b = hashlib.sha256(cand).digest()
        ok2, w2 = check_secp256k1_privkey(sha_b)
        if ok2:
            secp_hits.append((sha_b.hex(), w2))
            print(f"\n🔥🔥🔥 ¡SECP256K1 HIT POR SHA-256! Wallet: {w2} | Hash: {sha_b.hex()}")

    # 7.2 Evaluación en Candados OpenSSL AES-256-CBC (sha256 y md5)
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
print("RESUMEN DE RESULTADOS — PASO 4.9")
print("=" * 80)
print(f"Total candidatos de contraseña únicos: {len(candidate_passphrases)}")
print(f"Total evaluaciones criptográficas AES ejecutadas: {total_evals}")
print(f"Aciertos directos SECP256K1: {len(secp_hits)}")
print(f"Aciertos en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Aciertos en ct_p32_trailing.txt: {len(hits_p32)}")
print(f"Aciertos en ct_cosmic.txt: {len(hits_cosmic)}")

# 8. Persistencia de Resultados
output_data = {
    "paso": "4.9",
    "descripcion": "Criptoanálisis de Transposición Columnar VIC / Straddling Checkerboard sobre los 436 Tokens de faed",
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

with open(BASE_DIR / "paso_4_9_results.json", "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados persistidos exitosamente en {BASE_DIR / 'paso_4_9_results.json'}")
