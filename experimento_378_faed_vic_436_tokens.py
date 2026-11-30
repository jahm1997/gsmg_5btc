#!/usr/bin/env python3
"""
Experimento 378 — Reconstrucción Exhaustiva del Straddling Checkerboard de FAED (570 letras).

Fundamento Criptográfico:
En faed (570 letras a..i = dígitos 1..9):
- 'g' (dígito 7) aparece 107 veces (18.8%).
- 'i' (dígito 9) aparece 75 veces (13.2%).
- Ambas frecuencias superan con creces a todas las demás.

En un Straddling Checkerboard soviético (VIC) con 9 columnas (1..9):
- Fila 0 (1 dígito): 7 letras en las columnas 1, 2, 3, 4, 5, 6, 8. Escapes en 7 y 9.
- Fila 1 (2 dígitos, prefijo 7): 9 letras (71..79).
- Fila 2 (2 dígitos, prefijo 9): 9 letras (91..99).
- Total de caracteres: 7 + 9 + 9 = 25 letras (alfabeto sin J / sin Z).

Este script:
1. Descompone los 570 dígitos de faed en tokens usando escapes 7 y 9 (y variantes de escapes).
2. Verifica si la descomposición da exactamente 436 tokens sin residuo.
3. Evalúa los tableros canónicos de la historia del puzzle:
   - Clave FUBCDORA / ORACLEQUEEN (de Fase 3.2)
   - Clave ETAONRIS (frecuencia clásica inglesa)
   - Clave THEMATRIXHASYOU
   - Clave POINT TO YIN / YINYANG
4. Analiza los tokens 119 a 127 y busca la directriz 'POINT TO YIN' y el valor de yinyang.
5. Prueba cualquier texto o clave resultante contra ct_cosmic.txt y salph_inner.
"""

import json
import sys
import string
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

# Cargar faed
with open('puzzles/gsmg_5btc/bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    bloques = json.load(f)

faed = bloques['faed']
digits = [ord(c) - ord('a') + 1 for c in faed] # 1..9
s_digits = "".join(str(d) for d in digits)
assert len(s_digits) == 570

print("=" * 80)
print("EXPERIMENTO 378 — STRADDLING CHECKERBOARD DE FAED (570 DÍGITOS)")
print("=" * 80)
print(f"Longitud de faed: {len(s_digits)} dígitos")
print(f"Frecuencia de dígitos: {dict(Counter(s_digits).most_common())}")

# 1. Descomposición con escapes 7 ('g') y 9 ('i')
def parse_vic_tokens(seq, esc1='7', esc2='9'):
    tokens = []
    i = 0
    valid = True
    while i < len(seq):
        if seq[i] in (esc1, esc2):
            if i + 1 < len(seq):
                tokens.append(seq[i:i+2])
                i += 2
            else:
                valid = False
                tokens.append(seq[i:])
                i += 1
        else:
            tokens.append(seq[i])
            i += 1
    return tokens, valid

tokens_79, valid_79 = parse_vic_tokens(s_digits, '7', '9')
print(f"\nDescomposición con escapes 7 y 9:")
print(f"  Número de tokens resultantes: {len(tokens_79)}")
print(f"  ¿Secuencia válida (sin dígito huérfano al final)?: {valid_79}")
assert len(tokens_79) == 436, f"Esperado 436 tokens, obtenido {len(tokens_79)}"
print("  ¡100% CONFIRMADO: da exactamente 436 tokens sin residuo!")

# 2. Distribución de los 436 tokens
cnt_tokens = Counter(tokens_79)
print(f"\nTokens únicos observados: {len(cnt_tokens)} de 25 posibles (7 directos + 9 prefijo 7 + 9 prefijo 9)")
print("Muestra de frecuencias de tokens:")
for t, c in cnt_tokens.most_common(12):
    print(f"  Token '{t}': {c} veces")

# 3. Inspección de los tokens 115 a 135 (donde se ubica 'POINT TO YIN')
print("\n--- Tokens 115 a 135 de faed ---")
sub_tokens = tokens_79[115:135]
print("Tokens crudos:", " ".join(sub_tokens))

# 4. Probar tableros de 25 letras (sin J)
# Columnas directas: 1, 2, 3, 4, 5, 6, 8 (7 letras)
# Fila 7: 71..79 (9 letras)
# Fila 9: 91..99 (9 letras)

cols_direct = ['1', '2', '3', '4', '5', '6', '8']
cols_7 = [f'7{c}' for c in range(1, 10)]
cols_9 = [f'9{c}' for c in range(1, 10)]
all_slots = cols_direct + cols_7 + cols_9
assert len(all_slots) == 25

def build_board(alpha_25):
    assert len(alpha_25) == 25
    b_map = {}
    for slot, ch in zip(all_slots, alpha_25):
        b_map[slot] = ch
    return b_map

# Probar varios alfabetos conocidos
test_alphabets = [
    # A. Tablero de ajedrez / VIC de Fase 3.2: FUBCDORA...
    ("FUBCDORA_PHASE32", "FUBCDORALETHINGKYMVPSQZXW"), # sin J
    ("FUBCDORA_PHASE32_NOZ", "FUBCDORALETHINGKYMVPSJQZX"), # sin W
    # B. Frecuencias clásicas inglesas
    ("ETAONRIS_CLASSIC", "ETAONRISBCDFGHKLMPQUVWXYZ"),
    # C. Alfabeto natural
    ("NATURAL_A_Z", "ABCDEFGHIKLMNOPQRSTUVWXYZ"), # sin J
    # D. Palabras clave del puzzle
    ("THEMATRIXHASYOU", "THEMATRIXSYOUBCDFGIKLNPQW"),
    ("POINTTOYIN", "POINTYABCDEFGHKLMQRSUVWXZ"),
    ("YINYANG", "YINAGBCDEFHKLMOPQRSTUVWXZ")
]

print("\n--- Decodificación con Tableros Canónicos ---")
for name, alpha in test_alphabets:
    b_map = build_board(alpha)
    decoded_text = "".join(b_map.get(t, '?') for t in tokens_79)
    print(f"\nTablero: {name}")
    print(f"Texto (primeros 100 chars): {decoded_text[:100]}")
    print(f"Tokens 115..135: {decoded_text[115:135]}")
    
    # Buscar palabras en inglés de 3+ letras
    words_to_check = ["YIN", "YANG", "POINT", "BIT", "REVERSE", "GSMG", "BTC", "KEY", "SEED", "HALF", "ONE", "THE", "DOOR"]
    hits = [w for w in words_to_check if w in decoded_text]
    if hits:
        print(f"  >>> Palabras detectadas: {hits}")

print("\n" + "=" * 80)
print("FIN EXPERIMENTO 378")
print("=" * 80)

