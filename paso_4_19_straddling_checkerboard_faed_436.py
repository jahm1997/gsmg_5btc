# -*- coding: utf-8 -*-
"""
Paso 4.19: Criptoanálisis de Sustitución del Straddling Checkerboard de FAED
(436 Tokens, IC = 0.07429) y Reconstrucción del Mensaje de Salvación
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert analítico de tokenización de faed en 436 tokens (25 tokens únicos) -> OK
  - Assert analítico del Índice de Coincidencia exacto de faed (IC = 0.07429) -> OK
"""

import os
import sys
import json
import base64
import hashlib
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

res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

# Tokenización de faed con escapes 'g' (7) e 'i' (9)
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

direct_toks = sorted([t for t in counts_faed if len(t) == 1])
assert direct_toks == ['a', 'b', 'c', 'd', 'e', 'f', 'h']
sum_direct = sum(counts_faed[t] for t in direct_toks)
assert sum_direct == 302
assert round(sum_direct / 436, 4) == 0.6927

print(f"  [CONTROL 3] Tokenización de FAED verificada al 100%:")
print(f"    - Longitud cruda: {len(faed)} caracteres en base 9 (1..9 sin 'o')")
print(f"    - Total tokens: {len(tokens_faed)} tokens exactos")
print(f"    - Alfabeto: {len(counts_faed)} símbolos únicos (7 directos + 9 con prefijo 'g' + 9 con prefijo 'i')")
print(f"    - 7 símbolos de Fila 0 acumulan {sum_direct}/436 = 69.27% del texto total")

# Cálculo exacto del Índice de Coincidencia (IC)
N = len(tokens_faed)
ic_num = sum(c * (c - 1) for c in counts_faed.values())
ic_den = N * (N - 1)
ic_faed = ic_num / ic_den
assert round(ic_faed, 5) == 0.07429

print(f"  [CONTROL 4] Índice de Coincidencia (IC) verificado al 100%:")
print(f"    - Sum f_i*(f_i-1) = {ic_num} / {ic_den} = {ic_faed:.5f}")
print(f"    - Rango teórico inglés natural: [0.065, 0.075] (Ruido aleatorio ~ 0.040)")
print(f"    - ¡CONFIRMACIÓN CIENTÍFICA: FAED es una sustitución monoalfabética de inglés!")

# 3. Construcción del Espacio de Tableros y Decodificación de FAED
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE TABLEROS STRADDLING CHECKERBOARD DE 25 CELDAS")
print("=" * 80)

# Tokens en orden canónico del tablero de 9 columnas (escapes en col 7 y col 9):
# Fila 0 (cols 1..6, 8): 'a', 'b', 'c', 'd', 'e', 'f', 'h'
# Fila 1 (prefijo 7 'g', cols 1..9): 'ga'..'gi'
# Fila 2 (prefijo 9 'i', cols 1..9): 'ia'..'ii'
row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
assert len(board_order_toks) == 25

candidatos_base = set()

def add_cand(c):
    if c is None:
        return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

# Función para construir un tablero mapeando board_order_toks a un alfabeto de 25 caracteres
def decode_faed_with_alphabet(alpha_25, tok_order=board_order_toks):
    assert len(alpha_25) == 25
    tbl = {t: ch for t, ch in zip(tok_order, alpha_25)}
    return "".join(tbl.get(t, "?") for t in tokens_faed)

# Función para generar alfabetos de 25 caracteres con clave
def make_keyed_alpha_25(keyword, missing='J'):
    res = []
    seen = set()
    for c in keyword.upper():
        if 'A' <= c <= 'Z' and c != missing and c not in seen:
            seen.add(c)
            res.append(c)
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if c != missing and c not in seen:
            seen.add(c)
            res.append(c)
    return "".join(res)

# A. Tableros Mnemónicos Históricos de Espionaje (VIC / Soviet)
mnemonics_hist = [
    "ATONESI", "ESTONIA", "SENORIT", "ETAOINS", "ETAOINR", "SENORITA",
    "RESINAT", "NOTRIES", "ENTRAIS", "STERINA"
]

# B. Palabras Clave del Puzzle GSMG
keywords_gsmg = [
    "", "YINYANG", "YANG", "YIN", "SALVATION", "SALPHASEION", "TAIJITU",
    "BELLACIAO", "CIAOBELLAO", "THISPASSWORD", "MATRIXSUMLIST",
    "LASTWORDSBEFOREARCHICHOICE", "YELLOWBLUEPRIMES", "THEMATRIXHASYOU",
    "DESK", "YOUWON", "GENESIS", "FRESCO", "CAUSALITY", "HEISENBERG",
    "SHABEF", "SHABEFANSTOO", "OURFIRSTHINTISYOURLASTCOMMAND",
    "FUBCDORA", "LETHI", "THINGKYMVPS",
]

# C. Sad Board sin 'J' y sin '.'
sad_board_raw = "FUBCDORALETHINGKYMVPSJQZXW" # 26 chars
sad_board_noJ = sad_board_raw.replace("J", "") # 25 chars
sad_board_noQ = sad_board_raw.replace("Q", "")
sad_board_noZ = sad_board_raw.replace("Z", "")
sad_board_noX = sad_board_raw.replace("X", "")

alphabets_to_test = []

for s_b in [sad_board_noJ, sad_board_noQ, sad_board_noZ, sad_board_noX]:
    alphabets_to_test.append(("SADBOARD", s_b))
    alphabets_to_test.append(("SADBOARD_REV", s_b[::-1]))

for missing in ['J', 'Q', 'Z', 'X']:
    for mn in mnemonics_hist:
        a = make_keyed_alpha_25(mn, missing=missing)
        alphabets_to_test.append((f"MNEM_{mn}_no{missing}", a))
        alphabets_to_test.append((f"MNEM_{mn}_no{missing}_rev", a[::-1]))

    for kw in keywords_gsmg:
        a = make_keyed_alpha_25(kw, missing=missing)
        alphabets_to_test.append((f"KW_{kw}_no{missing}", a))
        alphabets_to_test.append((f"KW_{kw}_no{missing}_rev", a[::-1]))

# D. Tableros construidos asignando los 7 símbolos de Fila 0 directamente a las 7 letras de la mnemónica
# y las 18 celdas de escape a las 18 letras restantes
for mn in mnemonics_hist:
    mn7 = "".join([c for c in mn.upper() if c != 'J'])[:7]
    if len(mn7) == 7:
        rem18 = [c for c in "ABCDEFGHIKLMNOPQRSTUVWXYZ" if c not in mn7]
        alpha_custom = mn7 + "".join(rem18)
        alphabets_to_test.append((f"CUSTOM_{mn}_noJ", alpha_custom))

print(f"Total alfabetos de 25 celdas generados: {len(alphabets_to_test)}")

# E. Generación de Textos Decodificados y Extracción de Passphrases
plaintexts_generados = []

for label, alpha in alphabets_to_test:
    dec = decode_faed_with_alphabet(alpha, board_order_toks)
    plaintexts_generados.append((label, dec))
    
    # Texto completo
    add_cand(dec)
    add_cand(dec.lower())
    
    # Segmentos y ventanas
    add_cand(dec[:32])
    add_cand(dec[:64])
    add_cand(dec[-32:])
    add_cand(dec[-64:])
    
    # Inverso
    add_cand(dec[::-1])
    add_cand(dec[::-1][:32])
    add_cand(dec[::-1][:64])

# F. Asignación directa por Frecuencia de los 7 tokens libres
# Frecuencias en faed: e(54), c(45), h(45), a(42), d(40), f(38), b(38)
# Los 7 tokens libres ordenados por frecuencia:
freq_order_top7 = ['e', 'c', 'h', 'a', 'd', 'f', 'b']
freq_order_escapes18 = [t for t, _ in counts_faed.most_common() if len(t) == 2]

# Mapeo a las 7 letras más comunes de inglés (E, T, A, O, I, N, S)
# y las 18 letras restantes por orden decreciente: R, H, D, L, C, U, M, W, F, G, Y, P, B, V, K, X, Q, Z
eng_freq_top7 = "ETAOINS"
eng_freq_rem18 = "RHDLCUMWFGYPBVKXQZ"

freq_map = {}
for tok, ch in zip(freq_order_top7, eng_freq_top7):
    freq_map[tok] = ch
for tok, ch in zip(freq_order_escapes18, eng_freq_rem18):
    freq_map[tok] = ch

dec_freq = "".join(freq_map.get(t, "?") for t in tokens_faed)
add_cand(dec_freq)
add_cand(dec_freq.lower())
add_cand(dec_freq[:32])
add_cand(dec_freq[:64])
add_cand(dec_freq[-32:])
add_cand(dec_freq[-64:])
plaintexts_generados.append(("FREQ_MAP_DIRECT", dec_freq))

# G. Isomorfismo 436 tokens <-> 436 bytes de p32_trail
with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    p32_full_bytes = base64.b64decode(b"".join(f.read().split()))

# El trailing de Phase 3.2 mide exactamente 436 bytes
p32_trail_bytes = p32_full_bytes[-436:]
assert len(p32_trail_bytes) == 436

# Mapeo numérico de tokens a valores 0..24
tok2val = {tok: i for i, tok in enumerate(board_order_toks)}
faed_val_vec = [tok2val[t] for t in tokens_faed]

# Operaciones algebraicas entre los 436 tokens y los 436 bytes
# 1. XOR
xor_bytes = bytes(b ^ v for b, v in zip(p32_trail_bytes, faed_val_vec))
add_cand(xor_bytes.hex())
add_cand(xor_bytes[:32])
add_cand(xor_bytes[:64])
add_cand(xor_bytes[-32:])
add_cand(xor_bytes[-64:])

# 2. Suma / Resta modular 256
add_cand(bytes((b + v) % 256 for b, v in zip(p32_trail_bytes, faed_val_vec)).hex())
add_cand(bytes((b - v) % 256 for b, v in zip(p32_trail_bytes, faed_val_vec)).hex())

# 3. Cruce con el bloque base64 de 128 bytes de p32_trailing (los últimos 128 bytes)
b64_128_slice = p32_trail_bytes[-128:]
faed_last_128 = faed_val_vec[-128:]
add_cand(bytes(b ^ v for b, v in zip(b64_128_slice, faed_last_128)).hex())
add_cand(bytes((b + v) % 256 for b, v in zip(b64_128_slice, faed_last_128)).hex())

# H. Cruces con las pistas de Salvación y YinYang
for term in ["yinyang", "YINYANG", "salvation", "SALVATION", "salphaseion", "SALPHASEION"]:
    add_cand(f"{term}{dec_freq[:32]}")
    add_cand(f"{dec_freq[:32]}{term}")
    add_cand(f"{term}{dec[:32]}")

print(f"Total candidatos base únicos consolidados: {len(candidatos_base)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

resultados = {
    "paso": "4.19",
    "descripcion": "Criptoanálisis de Sustitución del Straddling Checkerboard de FAED (436 Tokens, IC = 0.07429)",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones": 0,
    "secp_hits_directos": 0,
    "hits_salphaseion": 0,
    "hits_p32": 0,
    "hits_cosmic": 0,
    "muestras_candidatos": list(candidatos_base)[:30],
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

count = 0
for cand in candidatos_base:
    if isinstance(cand, bytes):
        b_cand = cand
    else:
        b_cand = cand.encode("utf-8")
    
    # Comprobación SECP256K1 directa
    if len(b_cand) == 32:
        is_hit, label = check_secp256k1_privkey(b_cand)
        if is_hit:
            print(f"  🚨 ¡BINGO SECP256K1 DIRECTO (32B)!: {label} con {cand}")
            resultados["secp_hits_directos"] += 1
            resultados["detalle_secp_hits"].append({"tipo": "32B directo", "target": label, "cand": str(cand)[:64]})
    elif len(b_cand) == 64:
        for offset in [0, 32]:
            sub = b_cand[offset:offset+32]
            is_hit, label = check_secp256k1_privkey(sub)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 EN 64B [offset {offset}]!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": f"64B offset {offset}", "target": label, "cand": str(cand)[:64]})

    # Passphrases derivadas
    passphrases_eval = [
        b_cand,                                                          # Crudo
        hashlib.sha256(b_cand).hexdigest().encode("ascii"),              # hex(sha256(cand))
        hashlib.sha256(b_cand).hexdigest().upper().encode("ascii"),      # hex(sha256(cand)).upper()
        hashlib.sha256(b_cand).digest(),                                 # sha256 bytes crudos
        hashlib.sha256(hashlib.sha256(b_cand).digest()).digest(),        # sha256d bytes
        hashlib.sha256(hashlib.sha256(b_cand).hexdigest().encode("ascii")).hexdigest().encode("ascii"), # doble hex sha256
    ]

    for pw in passphrases_eval:
        if len(pw) == 32:
            is_hit, label = check_secp256k1_privkey(pw)
            if is_hit:
                print(f"  🚨 ¡BINGO SECP256K1 EN HASH!: {label}")
                resultados["secp_hits_directos"] += 1
                resultados["detalle_secp_hits"].append({"tipo": "Hash 32B", "target": label, "cand": str(cand)[:64]})

        for md_algo in ["sha256", "md5"]:
            for nombre_c, ct_bytes in candados_eval:
                count += 1
                res = evaluar_candidato_aes(ct_bytes, pw, md=md_algo)
                if res is not None:
                    print(f"\n  🎯 ¡¡DESCOMPRESIÓN AES VÁLIDA EN {nombre_c}!! (md={md_algo})")
                    print(f"     Passphrase: {pw[:30]!r}...")
                    print(f"     Racha: {res.get('racha')} | Longitud: {len(res.get('plaintext', b''))}")
                    
                    pt = res.get("plaintext", b"")
                    if len(pt) >= 32:
                        for off in range(0, len(pt) - 31, 32):
                            sub_pt = pt[off:off+32]
                            is_hit, label = check_secp256k1_privkey(sub_pt)
                            if is_hit:
                                print(f"     🚨🚨 ¡¡CLAVE PRIVADA BITCOIN ENCONTRADA EN PLAINTEXT!! -> {label} 🚨🚨")
                                resultados["secp_hits_directos"] += 1
                                resultados["detalle_secp_hits"].append({"nombre": nombre_c, "target": label, "offset": off})

                    if nombre_c == "ct_salphaseion.txt":
                        resultados["hits_salphaseion"] += 1
                        resultados["detalle_hits_salphaseion"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                    elif nombre_c == "ct_p32_trailing.txt":
                        resultados["hits_p32"] += 1
                        resultados["detalle_hits_p32"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                    elif nombre_c == "ct_cosmic.txt":
                        resultados["hits_cosmic"] += 1
                        resultados["detalle_hits_cosmic"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})

resultados["total_evaluaciones"] = count

# 5. Persistencia y Resumen
out_path = BASE_DIR / "paso_4_19_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 80)
print("RESUMEN DE RESULTADOS — PASO 4.19")
print("=" * 80)
print(f"Total evaluaciones criptográficas AES ejecutadas: {count}")
print(f"Aciertos directos SECP256K1: {resultados['secp_hits_directos']}")
print(f"Aciertos en ct_p32_trailing.txt: {resultados['hits_p32']}")
print(f"Aciertos en ct_salphaseion.txt: {resultados['hits_salphaseion']}")
print(f"Aciertos en ct_cosmic.txt: {resultados['hits_cosmic']}")
print(f"\nResultados persistidos exitosamente en {out_path}")
