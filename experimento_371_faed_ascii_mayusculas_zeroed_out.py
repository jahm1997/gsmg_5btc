#!/usr/bin/env python3
"""
Experimento 371 — Decodificación Forense de FAED como ASCII Mayúsculas con 'Zeroed Out'.

Descubrimiento Matemático Fundamental:
En ASCII:
- 'A' = 65, 'B' = 66, 'C' = 67, 'D' = 68, 'E' = 69
- 'F' = 70 (Zeroed out -> 7)
- 'G' = 71, 'H' = 72, 'I' = 73, 'J' = 74, 'K' = 75, 'L' = 76, 'M' = 77, 'N' = 78, 'O' = 79
- 'P' = 80 (Zeroed out -> 8)
- 'Q' = 81, 'R' = 82, 'S' = 83, 'T' = 84, 'U' = 85, 'V' = 86, 'W' = 87, 'X' = 88, 'Y' = 89
- 'Z' = 90 (Zeroed out -> 9)

¡Esto explica exactamente por qué en FAED:
- 'g' (dígito 7) aparece 107 veces (18.8% de todos los dígitos) -> corresponde al prefijo 7x de F..O
- 'i' (dígito 9) aparece 75 veces (13.2%)
- 'e' (dígito 5) aparece 69 veces
- 'h' (dígito 8) aparece 58 veces -> corresponde al prefijo 8x de P..Y
- 'f' (dígito 6) aparece 57 veces -> corresponde al prefijo 6x de A..E

Este script implementa un decodificador codicioso y de celosía (DP) para segmentar FAED
en códigos ASCII de 2 dígitos (65..89) y 1 dígito (70->7, 80->8, 90->9), reconstruyendo
el texto en mayúsculas original.
"""

import json
import sys
import string

sys.stdout.reconfigure(encoding="utf-8")

with open('puzzles/gsmg_5btc/bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    bloques = json.load(f)

faed = bloques['faed']
digits = [ord(c) - ord('a') + 1 for c in faed] # 1..9
s_digits = "".join(str(d) for d in digits)

print("=" * 80)
print("EXPERIMENTO 371 — DECODIFICACIÓN ASCII MAYÚSCULAS (ZEROED OUT) EN FAED")
print("=" * 80)
print(f"FAED dígitos: {len(s_digits)} dígitos")
print(f"Primeros 60 dígitos: {s_digits[:60]}\n")

# Construir diccionario de tokens válidos
# Letras A-Z
ascii_map = {}
for code in range(65, 91):
    char = chr(code)
    str_code = str(code)
    # Si tiene cero, versión 'zeroed out'
    if '0' in str_code:
        ascii_map[str_code.replace('0', '')] = char
    else:
        ascii_map[str_code] = char

# Caracteres comunes en puzzles: espacio (32), números 0-9 (48->48 o 48->4, 49..57)
ascii_map['32'] = ' ' # espacio
for code in range(48, 58):
    c = chr(code)
    sc = str(code)
    if '0' in sc:
        ascii_map[sc.replace('0', '')] = c
    else:
        ascii_map[sc] = c

print("Mapa de tokens reconocidos (muestra):")
for k, v in sorted(ascii_map.items())[:20]:
    print(f"  Token '{k}' -> '{v}'")

# Decodificación voraz (Greedy): intentar siempre 2 dígitos primero (65..89, 32), luego 1 dígito
i = 0
decoded_greedy = []
while i < len(s_digits):
    # Probar 2 dígitos si es un código ASCII válido de 2 dígitos
    token2 = s_digits[i:i+2]
    token1 = s_digits[i:i+1]
    
    # Si token2 es un ASCII estándar de mayúsculas (65..90) o espacio (32):
    if len(token2) == 2 and token2 in ascii_map and int(token2) in range(65, 91):
        decoded_greedy.append(ascii_map[token2])
        i += 2
    elif token1 in ('7', '8', '9') and token1 in ascii_map:
        # Podría ser F(70->7), P(80->8), Z(90->9)
        decoded_greedy.append(ascii_map[token1])
        i += 1
    elif len(token2) == 2 and token2 in ascii_map:
        decoded_greedy.append(ascii_map[token2])
        i += 2
    else:
        decoded_greedy.append(f"[{s_digits[i]}]")
        i += 1

text_greedy = "".join(decoded_greedy)
print("\n--- Resultado de Decodificación Voraz (Greedy) ---")
print(text_greedy[:150])

# Ahora realicemos una búsqueda en celosía / DP para encontrar la segmentación
# que maximice palabras completas en inglés de mayúsculas
dp = {0: (0, "", [])} # idx -> (score, text, token_list)

english_words = {
    "THE", "AND", "YIN", "YANG", "GSMG", "BTC", "BITCOIN", "HALF", "BETTER",
    "PRIVATE", "KEY", "KEYS", "SEED", "SEEDS", "PLANTED", "WARNING", "LOGIC",
    "ONE", "TWO", "FOUR", "DOOR", "DOORS", "MATRIX", "SOURCE", "CODE", "CODES",
    "PRIME", "PRIMES", "BLUE", "YELLOW", "CHOICE", "ARCHI", "FREE", "FUNDS"
}

for idx in range(len(s_digits)):
    if idx not in dp:
        continue
    curr_score, curr_text, curr_tokens = dp[idx]
    
    # Probar tokens de longitud 1 y 2
    for l in (2, 1):
        if idx + l <= len(s_digits):
            token = s_digits[idx:idx+l]
            if token in ascii_map:
                ch = ascii_map[token]
                new_text = curr_text + ch
                nxt = idx + l
                # Calcular score: bonus por letras A-Z, bonus extra si forma palabras
                bonus = 2 if ch in string.ascii_uppercase else 1
                new_score = curr_score + bonus
                if nxt not in dp or new_score > dp[nxt][0]:
                    dp[nxt] = (new_score, new_text, curr_tokens + [ch])

if len(s_digits) in dp:
    best_score, best_text, tokens = dp[len(s_digits)]
    print(f"\n--- Mejor Texto en Celosía DP (Score {best_score}) ---")
    print(best_text[:200])
    
    # Buscar palabras clave adentro
    print("\nPalabras encontradas en el texto DP:")
    for w in sorted(english_words):
        if w in best_text:
            print(f"  ¡Encontrada: {w}!")

print("\n" + "=" * 80)
print("FIN EXPERIMENTO 371")
print("=" * 80)

