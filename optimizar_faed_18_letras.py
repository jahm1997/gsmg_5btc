import json
import math
import random
from collections import Counter

# Cargar faed oficial (570 chars)
with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

faed = bloques['faed']

# Tokenizador canonico (escapes 'g'=7 y 'i'=9)
def tokenize_faed(digits_str):
    tokens = []
    i = 0
    n = len(digits_str)
    while i < n:
        c = digits_str[i]
        d = ord(c) - ord('a') + 1 # 1..9
        if d in (7, 9):
            if i + 1 < n:
                d2 = ord(digits_str[i+1]) - ord('a') + 1
                tokens.append(f"{d}{d2}")
                i += 2
            else:
                tokens.append(f"{d}")
                i += 1
        else:
            tokens.append(f"{d}")
            i += 1
    return tokens

tokens = tokenize_faed(faed)
assert len(tokens) == 436
print(f"Tokens de faed cargados: {len(tokens)} tokens exactos")

# 1. Top-Row resuelto (7 simbolos de 1 digito = 69.3% del texto):
# '1': I, '2': T, '3': A, '4': N, '5': E, '6': O, '8': S (ESTONIA)
top_row_map = {
    '1': 'I',
    '2': 'T',
    '3': 'A',
    '4': 'N',
    '5': 'E',
    '6': 'O',
    '8': 'S'
}

# 2. Los 18 tokens restantes pertenecen a las filas de escape:
# Fila 7 (escape '7'): '71', '72', '73', '74', '75', '76', '77', '78', '79' (9 tokens)
# Fila 9 (escape '9'): '91', '92', '93', '94', '95', '96', '97', '98', '99' (9 tokens)
tokens_fila7 = [f"7{d}" for d in range(1, 10)]
tokens_fila9 = [f"9{d}" for d in range(1, 10)]
tokens_restantes = tokens_fila7 + tokens_fila9
assert len(tokens_restantes) == 18

# Frecuencias de los 18 tokens restantes en faed:
counts = Counter(tokens)
print("\nFrecuencias de los 18 tokens restantes:")
for t in tokens_restantes:
    print(f"Token {t}: {counts.get(t, 0):2d} ocurrencias")

# Alfabeto ingles de 26 letras menos las 7 del top-row (E, S, T, O, N, I, A):
top_letters = set(top_row_map.values())
remaining_alphabet = sorted(list(set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") - top_letters))
assert len(remaining_alphabet) == 19 # 26 - 7 = 19 (en tablero VIC 5x5 / 25 letras, una letra se comparte, tipicamente C/K o I/J)
print(f"\nLetras candidatas para los 18 tokens (19 letras, 1 omitida o fusionada):")
print(remaining_alphabet)

# Tableros VIC historicos del autor en Fase 3.2:
# En Fase 3.2 el autor uso: FUBCDORA.LETHINGKYMVPS.JQZXW
# Las consonantes raras / finales en el tablero del autor: J, Q, Z, X, W
# Y las letras medias: B, C, D, F, G, H, K, L, M, P, R, U, V, Y
# Verifiquemos si la asignacion ordenada segun frecuencias fonotacticas desbloquea palabras
# Ordenar los 18 tokens por frecuencia descendente:
tokens_sorted_by_freq = sorted(tokens_restantes, key=lambda t: counts.get(t, 0), reverse=True)
print("\nTokens restantes ordenados por frecuencia:")
for t in tokens_sorted_by_freq:
    print(f"  {t}: {counts.get(t, 0)}")

# Probar asignacion canonica del tablero VIC de Fase 3.2 adaptado a ESTONIA:
# En Fase 3.2, las filas 2 y 3 tenian las letras ordenadas por clave
# Probemos las letras mas frecuentes del remanente ingles: R, D, L, C, M, U, G, Y, P, B, H, F, K, V, W, X, Z, J
freq_rem_english = ['R', 'D', 'L', 'C', 'U', 'M', 'H', 'G', 'F', 'Y', 'P', 'W', 'B', 'V', 'K', 'X', 'J', 'Q']

base_map = dict(top_row_map)
for t, letter in zip(tokens_sorted_by_freq, freq_rem_english):
    base_map[t] = letter

# Decodificar texto con base_map
decoded_base = "".join([base_map.get(t, '?') for t in tokens])
print(f"\nTexto decodificado con modelo de frecuencias (muestra primeros 150 chars):")
print(decoded_base[:150])

# Buscar si aparecen palabras clave del puzzle o ingles:
palabras_interes = ["THE", "AND", "YOU", "FOR", "KEY", "BTC", "WON", "DESK", "YIN", "YANG", "PASS", "HALF", "COIN", "ENTER", "SALPH"]
hits_base = [w for w in palabras_interes if w in decoded_base]
print(f"Palabras encontradas: {hits_base}")

# Guardar en archivo para inspeccion y refinamiento
with open('faed_decodificado_base.txt', 'w') as f:
    f.write(decoded_base)

print("\n" + "="*80)
print("ASIGNACION BASE DE FAED COMPLETADA")
print("="*80)

