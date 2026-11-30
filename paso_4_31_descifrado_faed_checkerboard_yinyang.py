# -*- coding: utf-8 -*-
"""
Paso 4.31: Criptoanálisis de Sustitución del Straddling Checkerboard de FAED
(436 Tokens, IC = 0.07429), Búsqueda de la Preimagen de YinYang y Desbloqueo de ct_salphaseion.txt
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - Control 1: ct_phase2.txt con sha256("causality") -> racha 648 OK
  - Control 2: ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Control 3: Tokenización analítica de faed en 436 tokens (25 tokens únicos) -> OK
  - Control 4: Índice de Coincidencia analítico exacto de faed (IC = 0.07429) -> OK
  - Control 5: Reconstrucción byte a byte de ct_salphaseion.txt -> OK
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import itertools

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

t0 = time.time()

# 1. Cargar candados auténticos
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    soup_data = json.load(f)

faed = soup_data["faed"]
dbbi = soup_data["dbbi"]
abba1 = soup_data["abba1"]

# 2. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Control 1
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

# Control 2
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

# Control 3: Tokenización de faed
tokens_faed = []
idx = 0
n_faed = len(faed)
while idx < n_faed:
    c = faed[idx]
    if c in ('g', 'i'):
        tokens_faed.append(c + faed[idx + 1])
        idx += 2
    else:
        tokens_faed.append(c)
        idx += 1

assert len(faed) == 570
assert len(tokens_faed) == 436
counts_faed = Counter(tokens_faed)
assert len(counts_faed) == 25
print(f"  [CONTROL 3] Tokenización de FAED verificada: 570 caracteres -> 436 tokens (25 símbolos únicos)")

# Control 4: Índice de Coincidencia (IC)
N = len(tokens_faed)
ic_num = sum(c * (c - 1) for c in counts_faed.values())
ic_den = N * (N - 1)
ic_faed = ic_num / ic_den
assert round(ic_faed, 5) == 0.07429
print(f"  [CONTROL 4] Índice de Coincidencia verificado: IC = {ic_faed:.5f} (Inglés natural [0.065, 0.075])")

# Control 5: Reconstrucción de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# 3. Construcción del Espacio de Tableros y Decodificación de FAED
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE TABLEROS STRADDLING CHECKERBOARD")
print("=" * 80)

# Fila 0 (cols directas): 'a', 'b', 'c', 'd', 'e', 'f', 'h'
# Fila 1 (escape 'g'): 'ga'..'gi'
# Fila 2 (escape 'i'): 'ia'..'ii'
row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
assert len(board_order_toks) == 25

candidatos_base = set()

def add_cand(c):
    if c is None:
        return
    if isinstance(c, bytes):
        try:
            c_str = c.decode('ascii', errors='ignore').strip()
        except Exception:
            c_str = ""
    else:
        c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

def make_keyed_alpha(keyword, missing='J'):
    res = []
    seen = set()
    for ch in keyword.upper():
        if 'A' <= ch <= 'Z' and ch != missing and ch not in seen:
            seen.add(ch)
            res.append(ch)
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if ch != missing and ch not in seen:
            seen.add(ch)
            res.append(ch)
    return "".join(res)

# Conjunto de Palabras Clave Cosmicas y Temáticas
keywords = [
    "", "YINYANG", "YANG", "YIN", "SALVATION", "SALPHASEION", "TAIJITU",
    "BELLACIAO", "CIAOBELLAO", "THISPASSWORD", "MATRIXSUMLIST",
    "LASTWORDSBEFOREARCHICHOICE", "YELLOWBLUEPRIMES", "THEMATRIXHASYOU",
    "DESK", "YOUWON", "GENESIS", "FRESCO", "CAUSALITY", "HEISENBERG",
    "SHABEF", "SHABEFANSTOO", "OURFIRSTHINTISYOURLASTCOMMAND",
    "FUBCDORA", "LETHI", "THINGKYMVPS", "ZION", "STRATEGIC", "BEAUTIFUL",
    "ARCHICHOICE", "ONEFORONE", "FOURFORONE", "ENTER"
]

missing_letters = ['J', 'Q', 'X', 'Z', 'W']

alphabets = []

# Alfabetos con clave estándar e inversa
for kw in keywords:
    for m in missing_letters:
        a = make_keyed_alpha(kw, m)
        alphabets.append((f"KW_{kw}_no{m}", a))
        alphabets.append((f"KW_{kw}_no{m}_rev", a[::-1]))

# Alfabeto del verso de ajedrez / Sad board
sad_board_raw = "FUBCDORALETHINGKYMVPSJQZXW"
for m in missing_letters:
    sb = sad_board_raw.replace(m, "")
    if len(sb) == 25:
        alphabets.append((f"SADBOARD_no{m}", sb))
        alphabets.append((f"SADBOARD_no{m}_rev", sb[::-1]))

# Mapeos basados en la mnemónica clásica de Fila 0
mnemonics = ["ATONESI", "ESTONIA", "SENORIT", "ETAOINS", "ETAOINR", "RESINAT", "NOTRIES"]
for mn in mnemonics:
    for m in ['J', 'Q', 'Z']:
        mn7 = "".join([c for c in mn.upper() if c != m])[:7]
        rem18 = [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if c != m and c not in mn7]
        if len(mn7) == 7 and len(rem18) == 18:
            a = mn7 + "".join(rem18)
            alphabets.append((f"MNEM7_{mn}_no{m}", a))
            alphabets.append((f"MNEM7_{mn}_no{m}_rev", a[::-1]))

print(f"Total alfabetos de 25 celdas generados: {len(alphabets)}")

# 4. Decodificación Sistemática y Extracción de Preimágenes
print("\n" + "=" * 80)
print("3. DECODIFICACIÓN DE FAED Y ANÁLISIS DE TEXTOS PLANOS")
print("=" * 80)

# Token frequencies
# e: 54, c: 45, h: 45, a: 42, d: 40, f: 38, b: 38
toks_sorted_freq = [t for t, _ in counts_faed.most_common()]
top7_toks = [t for t in toks_sorted_freq if len(t) == 1]
esc18_toks = [t for t in toks_sorted_freq if len(t) == 2]

# Map to English frequencies: ETAOINS
eng_freq7 = "ETAOINS"
eng_rem18 = "RHDLCUMWFGYPBVKXQZ"

freq_map = {}
for t, c in zip(top7_toks, eng_freq7):
    freq_map[t] = c
for t, c in zip(esc18_toks, eng_rem18):
    freq_map[t] = c

dec_freq_direct = "".join(freq_map.get(t, "?") for t in tokens_faed)
add_cand(dec_freq_direct)
add_cand(dec_freq_direct.lower())
add_cand(dec_freq_direct[:32])
add_cand(dec_freq_direct[:64])
add_cand(dec_freq_direct[-32:])
add_cand(dec_freq_direct[-64:])

# Evaluar decodificaciones con todos los alfabetos
decodificaciones = []
keywords_to_spot = ["YINYANG", "YINGYANG", "SALVATION", "SALPHASEION", "ZION", "CAUSALITY", "HALF", "LUCY", "KEYS", "ENTER"]

for label, alpha in alphabets:
    tbl = {t: ch for t, ch in zip(board_order_toks, alpha)}
    dec = "".join(tbl.get(t, "?") for t in tokens_faed)
    decodificaciones.append((label, dec))
    
    # Evaluar si contiene palabras clave del autor
    for kw_spot in keywords_to_spot:
        if kw_spot in dec:
            print(f"  🔍 MATCH KEYWORD '{kw_spot}' en {label}!")
            idx_spot = dec.index(kw_spot)
            # Extraer ventanas alrededor del hallazgo
            win_start = max(0, idx_spot - 32)
            win_end = min(len(dec), idx_spot + len(kw_spot) + 32)
            snippet = dec[win_start:win_end]
            add_cand(kw_spot)
            add_cand(kw_spot.lower())
            add_cand(snippet)
            add_cand(snippet.lower())
    
    # Añadir texto completo y segmentos notables
    add_cand(dec)
    add_cand(dec.lower())
    add_cand(dec[:32])
    add_cand(dec[:64])
    add_cand(dec[-32:])
    add_cand(dec[-64:])
    
    # Inverso
    add_cand(dec[::-1][:32])
    add_cand(dec[::-1][:64])

# Añadir construcciones combinadas con las palabras clave de salvación
for kw_term in ["yinyang", "salvation", "salphaseion", "zion"]:
    add_cand(kw_term)
    add_cand(kw_term.upper())
    add_cand(f"{kw_term}thispassword")
    add_cand(f"thispassword{kw_term}")
    add_cand(f"{kw_term}enter")
    add_cand(f"enter{kw_term}")
    add_cand(f"{kw_term}causality")

print(f"Total candidatos base únicos generados: {len(candidatos_base)}")

# 5. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("4. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (OpenSSL EVP + SECP256K1)")
print("=" * 80)

resultados = {
    "paso": "4.31",
    "descripcion": "Criptoanálisis de Sustitución del Straddling Checkerboard de FAED (436 Tokens, IC = 0.07429)",
    "total_candidatos_base": len(candidatos_base),
    "total_alfabetos_evaluados": len(alphabets),
    "total_evaluaciones_secp": 0,
    "total_evaluaciones_openssl": 0,
    "secp_hits_directos": 0,
    "hits_salphaseion": 0,
    "hits_p32": 0,
    "hits_cosmic": 0,
    "detalle_secp_hits": [],
    "detalle_hits_salphaseion": [],
    "detalle_hits_p32": [],
    "detalle_hits_cosmic": []
}

candados_eval = [
    ("ct_salphaseion.txt", ct_salph),
    ("ct_p32_trailing.txt", ct_p32),
    ("ct_cosmic.txt", ct_cosmic),
]

for cand in candidatos_base:
    b_cand = cand.encode('utf-8') if isinstance(cand, str) else cand
    
    # A. Comprobación SECP256K1
    if len(b_cand) == 32:
        resultados["total_evaluaciones_secp"] += 1
        is_hit, label = check_secp256k1_privkey(b_cand)
        if is_hit:
            print(f"  🚨 ¡BINGO SECP256K1 DIRECTO (32B)!: {label} con {cand}")
            resultados["secp_hits_directos"] += 1
            resultados["detalle_secp_hits"].append({"tipo": "32B", "target": label, "cand": str(cand)[:64]})
    elif len(b_cand) == 64:
        for offset in [0, 32]:
            sub = b_cand[offset:offset+32]
            resultados["total_evaluaciones_secp"] += 1
            is_hit, label = check_secp256k1_privkey(sub)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 EN 64B [offset {offset}]!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": f"64B_{offset}", "target": label, "cand": str(cand)[:64]})

    # B. Evaluación OpenSSL bajo la Ley shabef
    passphrases_eval = [
        hashlib.sha256(b_cand).hexdigest().encode("ascii"),          # Ley shabef canónica (hex minúscula)
        hashlib.sha256(b_cand).hexdigest().upper().encode("ascii"),  # shabef hex mayúscula
        hashlib.sha256(b_cand).digest(),                             # sha256 bytes crudos
        hashlib.sha256(hashlib.sha256(b_cand).digest()).hexdigest().encode("ascii"), # doble sha256 hex
        b_cand,                                                      # Crudo directo
    ]
    
    for pw in passphrases_eval:
        for c_name, c_bytes in candados_eval:
            for md in ["sha256", "md5"]:
                resultados["total_evaluaciones_openssl"] += 1
                res = evaluar_candidato_aes(c_bytes, pw, md=md)
                if res is not None:
                    racha = res.get("racha", 0)
                    if racha >= 16:
                        print(f"  🚨 ¡HIT OPENSSL en {c_name}! md={md}, racha={racha}, pw={pw[:32]}")
                        hit_info = {
                            "candado": c_name,
                            "md": md,
                            "racha": racha,
                            "pw": pw.decode('latin-1', errors='ignore')[:64],
                            "plain_snippet": res.get("plain", b"")[:64].decode('latin-1', errors='ignore')
                        }
                        if c_name == "ct_salphaseion.txt":
                            resultados["hits_salphaseion"] += 1
                            resultados["detalle_hits_salphaseion"].append(hit_info)
                        elif c_name == "ct_p32_trailing.txt":
                            resultados["hits_p32"] += 1
                            resultados["detalle_hits_p32"].append(hit_info)
                        elif c_name == "ct_cosmic.txt":
                            resultados["hits_cosmic"] += 1
                            resultados["detalle_hits_cosmic"].append(hit_info)

t1 = time.time()
resultados["tiempo_segundos"] = round(t1 - t0, 2)

print("\n" + "=" * 80)
print("5. RESUMEN DE EJECUCIÓN PASO 4.31")
print("=" * 80)
print(f"  Tiempo total: {resultados['tiempo_segundos']} s")
print(f"  Candidatos base evaluados: {resultados['total_candidatos_base']}")
print(f"  Alfabetos de 25 celdas evaluados: {resultados['total_alfabetos_evaluados']}")
print(f"  Evaluaciones SECP256K1: {resultados['total_evaluaciones_secp']}")
print(f"  Operaciones OpenSSL EVP: {resultados['total_evaluaciones_openssl']}")
print(f"  Hits en ct_salphaseion.txt: {resultados['hits_salphaseion']}")
print(f"  Hits en ct_p32_trailing.txt: {resultados['hits_p32']}")
print(f"  Hits en ct_cosmic.txt: {resultados['hits_cosmic']}")
print(f"  Hits SECP256K1 directos: {resultados['secp_hits_directos']}")

out_file = BASE_DIR / "paso_4_31_results.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en {out_file.name}")
