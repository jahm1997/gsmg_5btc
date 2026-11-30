#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 241: SOLVER EXHAUSTIVO DE CODIFICACIÓN LIBRE DE PREFIJO EN DBBI Y FAED
==================================================================================
Objetivo: Resolver la sustitución monoalfabética y descifrado determinista de los
bloques 'dbbi' (91 chars) y 'faed' (570 chars) bajo la estructura de tablero
straddling / números libres de prefijo {3..29}.

Oráculos evaluados:
- salph_inner (80B)
- p32_trailing (80B)
- cosmic (1328B - Cofre maestro BTC)
- urlblob (32B)
"""

import json
import base64
import hashlib
import random
import math
from collections import Counter
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# 1. Cargar datos
bloques = json.load(open(f"{BASE_DIR}/bloques_salphaseion.json", "r", encoding="utf-8"))
dbbi = bloques["dbbi"]
faed = bloques["faed"]

def load_oracle(fname):
    with open(f"{BASE_DIR}/{fname}", "r") as f:
        data = base64.b64decode(f.read().strip())
        return data[8:16], data[16:]

oracles = {
    "salph_inner": load_oracle("ct_salphaseion.txt"),
    "p32_trailing": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt")
}

def evp_kdf(password: bytes, salt: bytes, md_name='md5'):
    out = b""
    prev = b""
    while len(out) < 48:
        h = hashlib.new(md_name)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:32], out[32:48]

def test_oracle_hit(cand_bytes, label=""):
    if not cand_bytes: return False
    if isinstance(cand_bytes, str):
        cand_bytes = cand_bytes.encode('utf-8')
    for oname, (salt, ct) in oracles.items():
        for md in ['md5', 'sha256']:
            k, iv = evp_kdf(cand_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                    plain = pt[:-pad]
                    printable = sum(1 for b in plain if 32 <= b <= 126 or b in (10, 13)) / len(plain)
                    if printable > 0.65:
                        print(f"\n🔥🔥🔥 [ORACLE HIT {md.upper()}] Oracle: {oname} | Label: {label} | PT: {plain[:100]} 🔥🔥🔥")
                        return True
            except: pass
    return False

# 2. Tokenización
def tokenize(s, prefixes={'a', 'b'}):
    tokens = []
    i = 0
    while i < len(s):
        if s[i] in prefixes:
            if i + 1 < len(s):
                tokens.append(s[i:i+2])
                i += 2
            else:
                tokens.append(s[i])
                i += 1
        else:
            tokens.append(s[i])
            i += 1
    return tokens

tokens_dbbi = tokenize(dbbi, {'a', 'b'})
tokens_faed = tokenize(faed, {'a', 'b'})

print(f"=== ANÁLISIS DE TOKENIZACIÓN ===")
print(f"dbbi: {len(dbbi)} chars -> {len(tokens_dbbi)} tokens. Unicos: {len(set(tokens_dbbi))}")
print(f"faed: {len(faed)} chars -> {len(tokens_faed)} tokens. Unicos: {len(set(tokens_faed))}")

# 3. Mapeo a valores numéricos (a=1..i=9)
def token_to_val(t):
    if len(t) == 1:
        return ord(t) - ord('a') + 1
    elif len(t) == 2:
        return (ord(t[0]) - ord('a') + 1) * 10 + (ord(t[1]) - ord('a') + 1)
    return 0

vals_dbbi = [token_to_val(t) for t in tokens_dbbi]
uniq_vals = sorted(list(set(vals_dbbi)))
print(f"Valores únicos en dbbi ({len(uniq_vals)}): {uniq_vals}")

# 4. Evaluador de N-gramas en Inglés
# Bigramas y Trigramas más frecuentes en inglés
ENGLISH_BIGRAMS = {
    'th': 3.56, 'he': 3.07, 'in': 2.43, 'er': 2.05, 'an': 1.99, 're': 1.85, 'on': 1.76, 'at': 1.49,
    'en': 1.45, 'nd': 1.35, 'ti': 1.34, 'es': 1.34, 'or': 1.28, 'te': 1.20, 'of': 1.17, 'ed': 1.17,
    'is': 1.13, 'it': 1.12, 'al': 1.09, 'ar': 1.07, 'st': 1.05, 'to': 1.04, 'nt': 1.04, 'ng': 0.95,
    'se': 0.93, 'ha': 0.93, 'as': 0.87, 'ou': 0.87, 'io': 0.83, 'le': 0.83, 've': 0.83, 'co': 0.79,
    'me': 0.79, 'de': 0.76, 'hi': 0.76, 'ri': 0.73, 'ro': 0.73, 'ic': 0.70, 'ne': 0.69, 'ea': 0.69,
    'ra': 0.69, 'ce': 0.65, 'li': 0.62, 'ch': 0.60, 'll': 0.58, 'be': 0.58, 'ma': 0.57, 'si': 0.55,
    'om': 0.55, 'ur': 0.54
}

ENGLISH_TRIGRAMS = {
    'the': 1.81, 'and': 0.73, 'ing': 0.72, 'ent': 0.42, 'ion': 0.42, 'her': 0.36, 'for': 0.34,
    'tha': 0.33, 'nth': 0.33, 'int': 0.32, 'ere': 0.31, 'tio': 0.31, 'ter': 0.30, 'est': 0.28,
    'ers': 0.28, 'ati': 0.26, 'hat': 0.26, 'ate': 0.25, 'all': 0.25, 'eth': 0.24, 'hes': 0.24,
    'ver': 0.24, 'his': 0.24, 'oft': 0.22, 'ith': 0.21, 'fth': 0.21, 'sth': 0.21, 'oth': 0.21,
    'res': 0.21, 'ont': 0.20
}

def score_text(text):
    text = text.lower()
    score = 0.0
    for i in range(len(text) - 1):
        bg = text[i:i+2]
        if bg in ENGLISH_BIGRAMS:
            score += ENGLISH_BIGRAMS[bg]
    for i in range(len(text) - 2):
        tg = text[i:i+3]
        if tg in ENGLISH_TRIGRAMS:
            score += ENGLISH_TRIGRAMS[tg] * 2.0
    return score

# 5. Mapeos Deterministas
print("\n=== EVALUANDO MAPEOS DETERMINISTAS ===")
candidates = []

# Mapeo 1: Ascendente A1Z26 con offset +3 (4=A..29=Z, 3=' ')
s1 = ''.join(' ' if v == 3 else chr(ord('A') + v - 4) for v in vals_dbbi)
candidates.append((s1, "Linear Ascending (4=A..29=Z, 3=space)"))

# Mapeo 2: Atbash Inverso (29=A..4=Z, 3=' ')
s2 = ''.join(' ' if v == 3 else chr(ord('Z') - (v - 4)) for v in vals_dbbi)
candidates.append((s2, "Linear Descending / Atbash (29=A..4=Z, 3=space)"))

# Mapeo 3: Desplazamientos mod 26 para v in vals_dbbi (con 3 como espacio o letra)
for shift in range(26):
    s_shift = ''.join(' ' if v == 3 else chr(ord('a') + (v - 4 + shift) % 26) for v in vals_dbbi)
    candidates.append((s_shift, f"Caesar Shift +{shift} (3=space)"))
    s_shift_all = ''.join(chr(ord('a') + (v + shift) % 26) for v in vals_dbbi)
    candidates.append((s_shift_all, f"Caesar Shift +{shift} (all chars)"))

# Mapeo 4: ASCII 127 complement
for off in [127, 128]:
    s_127 = ''.join(chr(off - v) if 32 <= off - v <= 126 else '?' for v in vals_dbbi)
    candidates.append((s_127, f"ASCII {off} complement"))

# Testear candidatos deterministas contra oráculos y medir score
for cand, desc in candidates:
    sc = score_text(cand)
    test_oracle_hit(cand, desc)
    test_oracle_hit(cand.replace(" ", ""), desc + " (nospace)")
    test_oracle_hit(hashlib.sha256(cand.encode()).hexdigest(), desc + " (sha256 hex)")

# 6. Hill Climbing Monoalphabetic Substitution Solver
print("\n=== EJECUTANDO HILL-CLIMBING MONOALPHABETIC SOLVER EN DBBI (69 TOKENS) ===")

letters = list("etaoinshrdlcumwfgypbvkjxqz")
most_common_tokens = [t for t, _ in Counter(tokens_dbbi).most_common()]

best_overall_score = -1.0
best_overall_text = ""
best_overall_map = {}

# Ejecutar 500 reinicios de recocido / hill-climbing
random.seed(42)

for restart in range(300):
    # Generar mapeo inicial guiado por frecuencias
    current_letters = list(letters)
    random.shuffle(current_letters[:8])
    random.shuffle(current_letters[8:16])
    random.shuffle(current_letters[16:])
    
    current_map = {tok: current_letters[i] for i, tok in enumerate(most_common_tokens)}
    current_text = "".join(current_map[t] for t in tokens_dbbi)
    current_score = score_text(current_text)
    
    # 200 pasos de escalada por reinicio
    improved = True
    steps = 0
    while improved and steps < 300:
        improved = False
        steps += 1
        t1, t2 = random.sample(most_common_tokens, 2)
        # Swap
        current_map[t1], current_map[t2] = current_map[t2], current_map[t1]
        new_text = "".join(current_map[t] for t in tokens_dbbi)
        new_score = score_text(new_text)
        
        if new_score > current_score:
            current_score = new_score
            current_text = new_text
            improved = True
        else:
            # Revert
            current_map[t1], current_map[t2] = current_map[t2], current_map[t1]
            
    if current_score > best_overall_score:
        best_overall_score = current_score
        best_overall_text = current_text
        best_overall_map = dict(current_map)
        print(f"[Restart {restart:3d}] New Best Score: {best_overall_score:.2f} | Text: {best_overall_text[:60]}")
        test_oracle_hit(best_overall_text, f"HillClimb Best (score {best_overall_score:.2f})")

print(f"\nMejor texto encontrado por Hill Climbing:")
print(f"Texto: {best_overall_text}")
print(f"Score: {best_overall_score:.2f}")
print(f"Mapeo de tokens: {best_overall_map}")

# 7. Evaluación idéntica sobre FAED (483 tokens)
print("\n=== EVALUACIÓN IDÉNTICA EN FAED (483 TOKENS) ===")
most_common_faed = [t for t, _ in Counter(tokens_faed).most_common()]
print(f"Tokens más comunes en faed ({len(most_common_faed)}): {most_common_faed[:10]}")

# Usar el mapeo de dbbi en faed para los 14 tokens comunes
mapped_faed_tokens = []
unmapped_count = 0
for t in tokens_faed:
    if t in best_overall_map:
        mapped_faed_tokens.append(best_overall_map[t])
    else:
        mapped_faed_tokens.append('?')
        unmapped_count += 1

mapped_faed_text = "".join(mapped_faed_tokens)
print(f"FAED proyectado con el mejor mapa de DBBI ({unmapped_count} no mapeados de {len(tokens_faed)}):")
print(f"Muestra (primeros 120 chars): {mapped_faed_text[:120]}")
print(f"Score de FAED proyectado: {score_text(mapped_faed_text):.2f}")

print("\nExperimento 241 completado exitosamente.")

