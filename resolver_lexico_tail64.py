#!/usr/bin/env python3
"""
Paso A: Reconstrucción Léxica Continua de dbbi[27:80] (entre 'youwon' y 'seeds quick').

Longitudes:
- Posiciones 1..27: 'v' (pos 1), 'i' (pos 4), 'c' (pos 21) + 'youwon' (pos 22..27).
- Posiciones 81..89: 'seeds quick' (confirmado en Exp 361).
- Posiciones 90..91: ['g','p','y'], ['a','j','s'] -> 'ya' / 'pa' / 'ps' / 'as'
- Zona a resolver: Posiciones 28 a 80 (53 caracteres).

Para cada posición i en 28..80, tenemos las opciones discretas de letras derivadas de:
  dbbi[i] + {0, 9, 18} - M91[i] (mod 26)

Este script busca todas las secuencias de palabras del diccionario en inglés que pueden formarse
exactamente encadenando las opciones permitidas en cada posición de 28 a 80.
"""

import os
import sys
import glob
import re

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# 1. Cargar diccionario de palabras en inglés
dict_words = set()

# A) BIP-39 (2048 palabras)
bip39_path = "puzzles/gsmg_5btc/bip39_words.txt"
if os.path.exists(bip39_path):
    with open(bip39_path, encoding='utf-8') as f:
        dict_words.update(w.strip().lower() for w in f if len(w.strip()) >= 2)

# B) Palabras del corpus local
for f in glob.glob('puzzles/gsmg_5btc/**/*.md', recursive=True) + glob.glob('puzzles/gsmg_5btc/**/*.py', recursive=True):
    try:
        t = open(f, encoding='utf-8', errors='ignore').read().lower()
        w_found = re.findall(r'[a-z]{2,15}', t)
        dict_words.update(w_found)
    except Exception:
        pass

print(f"Diccionario cargado: {len(dict_words)} palabras únicas.")

# 2. Extraer opciones permitidas para las posiciones 28 a 80 (índices 27 a 79)
opciones = []
for k in range(27, 80):
    m = ord(M91[k]) - ord('A')
    d = ord(DBBI[k]) - ord('a')
    opts = []
    for add in (0, 9, 18):
        if d + add < 26:
            p = (d + add - m) % 26
            opts.append(chr(p + ord('a')))
    opciones.append(sorted(list(set(opts))))

print(f"Posiciones a resolver: {len(opciones)} (pos 28 a 80)")

# 3. Buscar palabras del diccionario que coincidan en cada subintervalo [start, start + len(word))
# matches_at[i] = lista de (palabra, end_pos)
matches_at = [[] for _ in range(len(opciones) + 1)]

for i in range(len(opciones)):
    for w in dict_words:
        w_len = len(w)
        if i + w_len <= len(opciones):
            # Comprobar si cada letra de w coincide con opciones[i + j]
            match = True
            for j in range(w_len):
                if w[j] not in opciones[i + j]:
                    match = False
                    break
            if match:
                matches_at[i].append((w, i + w_len))

print(f"Búsqueda léxica completada.")

# Mostrar palabras encontradas en los primeros tramos (pos 28 en adelante)
print("\n--- PALABRAS POSIBLES AL INICIO DE LA COLA (pos 28 en adelante) ---")
for w, end_p in matches_at[0]:
    if len(w) >= 3:
        print(f"  Inicio en pos 28: '{w}' (hasta pos {28 + len(w) - 1})")

# 4. Programación Dinámica para encontrar cadenas completas o casi completas
# dp[i] = lista de tuplas (score, frase_acumulada)
# Priorizamos palabras más largas
dp = [[] for _ in range(len(opciones) + 1)]
dp[0].append((0, []))

for i in range(len(opciones)):
    if not dp[i]:
        continue
    # Ordenar las mejores frases que llegan a la posición i
    dp[i].sort(key=lambda x: x[0], reverse=True)
    best_at_i = dp[i][:50] # podar a las 50 mejores
    
    # Probar avanzar con palabras del diccionario
    for w, end_p in matches_at[i]:
        if len(w) >= 2:
            score_delta = len(w) ** 1.5 # premiar palabras más largas
            for score, phrase in best_at_i:
                dp[end_p].append((score + score_delta, phrase + [w]))
                
    # O permitir saltar un carácter como conector/letra suelta si ninguna palabra encaja
    for char_opt in opciones[i]:
        for score, phrase in best_at_i:
            dp[i+1].append((score - 1.0, phrase + [char_opt]))

print("\n--- TOP SECUENCIAS COMPLETAS DE POS 28 A POS 80 ---")
dp[len(opciones)].sort(key=lambda x: x[0], reverse=True)
for idx, (score, phrase) in enumerate(dp[len(opciones)][:10], 1):
    phrase_str = " ".join(phrase)
    print(f"{idx}. (Score: {score:.1f}) -> {phrase_str}")

