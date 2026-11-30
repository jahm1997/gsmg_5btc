# -*- coding: utf-8 -*-
"""
Test de Alfabetos Clave (Keyed Alphabets) para faed (VIC Straddling Checkerboard)
Hipótesis: El creador construyó el tablero de faed usando una frase clave temática del puzzle,
tal como hizo en Phase 3.2 con 'FUBCD ORACLE THINGKY MVPS'.
"""

import json
from collections import Counter

# 1. Cargar faed y parsear tokens con straddlers 'g' e 'i'
d = json.load(open("puzzles/gsmg_5btc/bloques_salphaseion.json"))
faed = d["faed"]

markers = ('g', 'i')
tokens = []
i = 0
while i < len(faed):
    ch = faed[i]
    if ch not in markers:
        tokens.append(ch)
        i += 1
    else:
        tokens.append(faed[i:i+2])
        i += 2

assert len(tokens) == 436
unique_tokens = sorted(list(set(tokens)))
assert len(unique_tokens) == 25

# 7 de Fila 0 (sin prefijo)
row0_tokens = [t for t in unique_tokens if len(t) == 1] # a, b, c, d, e, f, h
# 9 de Fila 1 (prefijo 'g')
row1_tokens = [t for t in unique_tokens if t.startswith('g')]
# 9 de Fila 2 (prefijo 'i')
row2_tokens = [t for t in unique_tokens if t.startswith('i')]

print(f"Row 0 tokens ({len(row0_tokens)}): {row0_tokens}")
print(f"Row 1 tokens ({len(row1_tokens)}): {row1_tokens}")
print(f"Row 2 tokens ({len(row2_tokens)}): {row2_tokens}")

def make_keyed_alphabet(keyword, alphabet="ABCDEFGHIKLMNOPQRSTUVWXYZ"): # 25 letras (sin J)
    seen = set()
    res = []
    # Normalizar keyword (J -> I)
    kw_clean = keyword.upper().replace("J", "I")
    for c in kw_clean:
        if c in alphabet and c not in seen:
            seen.add(c)
            res.append(c)
    for c in alphabet:
        if c not in seen:
            seen.add(c)
            res.append(c)
    return "".join(res)

# Palabras clave candidatas
keywords = [
    "SALPHASEION", "SALVATION", "COSMIC DUALITY", "COSMIC", "DUALITY",
    "YINYANG", "YIN YANG", "YELLOW BLUE PRIMES", "MATRIXSUMLIST",
    "LASTWORDSBEFOREARCHICHOICE", "THISPASSWORD", "OUR FIRST HINT IS YOUR LAST COMMAND",
    "THE SEED IS PLANTED", "THE FLOWER BLOSSOMS", "CAUSALITY", "SAFENET LUNA HSM",
    "JACQUE FRESCO", "THE MATRIX HAS YOU", "HALF AND BETTER HALF",
    "GLOBALLY SUPPORTING MY GENERATION", "GSMG", "WHITE RABBIT",
    "NEVER GONNA GIVE YOU UP", "LUCY", "POINT TO YIN", "WRITTEN NOT HURRYING",
    "FOR HERE EVEN SOVIET", "SOVIET", "CHECKERBOARD", "STRADDLING",
    "ARCHITECT", "MEROVINGIAN", "LOGIC", "THE WARNING",
    "SENORITA", "ATONEIR", "ESTONIA", "ETIONAR" # Clásicos VIC
]

# Diccionario de palabras en inglés para medir legibilidad
COMMON_WORDS = set([
    "THE", "AND", "FOR", "THAT", "THIS", "WITH", "YOU", "NOT", "BUT", "ARE",
    "HINT", "POINT", "YIN", "YANG", "SOVIET", "HERE", "EVEN", "FOUR", "THEM",
    "CODE", "KEYS", "HALF", "BETTER", "SECRET", "PRIVATE", "BEFORE", "CHOICE",
    "FIRST", "LAST", "COMMAND", "ENTER", "PASSWORD", "SALVATION", "COSMIC",
    "BTC", "BITCOIN", "PRIZE", "TRUTH", "FREE", "WILL", "HUMAN", "WORLD"
])

def score_text(txt):
    score = 0
    words_found = []
    for w in COMMON_WORDS:
        count = txt.count(w)
        if count > 0:
            score += count * len(w) * 2
            words_found.append(f"{w}x{count}")
    return score, words_found

best_score = 0
best_result = None

# Probar diferentes órdenes de llenado:
# Orden A: Row0 (7) -> Row1 (9) -> Row2 (9)
# Orden B: Top 7 letras más comunes de la clave en Row0, resto en Row1 y Row2
# Orden C: Columnas (vertical)
for kw in keywords:
    alpha25 = make_keyed_alphabet(kw)
    
    # 1. Asignación directa horizontal: row0, row1, row2
    mapping_A = {}
    for idx, t in enumerate(row0_tokens):
        mapping_A[t] = alpha25[idx]
    for idx, t in enumerate(row1_tokens):
        mapping_A[t] = alpha25[7 + idx]
    for idx, t in enumerate(row2_tokens):
        mapping_A[t] = alpha25[16 + idx]
        
    text_A = "".join(mapping_A.get(t, '?') for t in tokens)
    sc_A, wf_A = score_text(text_A)
    if sc_A > best_score:
        best_score = sc_A
        best_result = (kw, "horizontal", sc_A, wf_A, text_A[:100])
        print(f"Nuevo Best! KW='{kw}' (horizontal) -> Score={sc_A} | Words: {wf_A[:5]}")
        print(f"  Snippet: {text_A[:100]}")

    # 2. Asignación con espacio en algún lugar de la fila
    # 3. Asignación clásica VIC: 7 letras más frecuentes (ej. A, T, O, N, E, I, R) en Row 0
    # y la clave completa en Row 1 y Row 2

print("\nBúsqueda de alfabetos clave terminada.")
if best_result:
    print(f"Mejor resultado: {best_result[0]} ({best_result[1]}) score={best_result[2]}")
    print(f"Palabras encontradas: {best_result[3]}")
    print(f"Snippet: {best_result[4]}")

