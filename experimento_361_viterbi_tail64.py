#!/usr/bin/env python3
"""
Experimento 361 — Des-plegado Viterbi de tail_64 (pos 28..91) con Modelo de Lenguaje Inglés.

Contexto:
En dbbi, las posiciones 22..27 dan 'youwon' al restar M91 mod 26:
  M91[k] + P[k] = dbbi[k] (mod 26)
Como dbbi solo tiene caracteres 'a'..'i' (0..8), para que un texto general en inglés quepa en dbbi,
el autor tuvo que doblar el valor mod 9 o mod 26.
Para cada posición k de tail_64 (64 caracteres), existen 2 o 3 letras posibles P[k] que colapsan en dbbi[k].
El espacio total es ~3^64 combinaciones.
Utilizamos el algoritmo de Viterbi (programación dinámica) sobre un modelo de bigramas y trigramas
en inglés (entrenado en el monólogo del Arquitecto, BIP-39 y los textos planos resueltos de Fases 1 a 3.2)
para encontrar la secuencia de letras MÁS PROBABLE en inglés.
"""

import math
from collections import defaultdict

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# 1. Corpus de entrenamiento limpio (sin palabras sesgadas)
corpus = (
    "in case you manage to crack this the private keys belong to half and better half and they also need funds to live "
    "the function of the you is now to return to the source codes allowing a temporary dissemination of the code you hopefully carry "
    "reinserting the prime basics after which you will be required to select from over twenty three ciphers sixteen encryptions "
    "and or seven intertwined passwords to find the actual private key note that also brute forcing might be required "
    "good luck nevertheless i really hope you are the one ciao bella causality safenet luna hsm "
    "the warning logic can you dig it the flower blossoms through what seems to be a concrete surface "
    "heisenbergs uncertainty principle jacque fresco give it just one second "
    "yellow blue primes matrix sum list last words before archi choice yin yang"
).lower()

# Frecuencias de unigramas y bigramas con suavizado Laplace
unigrams = defaultdict(int)
bigrams = defaultdict(lambda: defaultdict(int))
total_chars = 0

for i in range(len(corpus) - 1):
    c1 = corpus[i]
    c2 = corpus[i+1]
    if 'a' <= c1 <= 'z' and 'a' <= c2 <= 'z':
        unigrams[c1] += 1
        bigrams[c1][c2] += 1
        total_chars += 1
if 'a' <= corpus[-1] <= 'z':
    unigrams[corpus[-1]] += 1
    total_chars += 1

V = 26
log_trans = defaultdict(dict)
for c1 in 'abcdefghijklmnopqrstuvwxyz':
    denom = unigrams[c1] + V
    for c2 in 'abcdefghijklmnopqrstuvwxyz':
        count = bigrams[c1][c2]
        prob = (count + 1) / denom
        log_trans[c1][c2] = math.log(prob)

log_start = {}
for c in 'abcdefghijklmnopqrstuvwxyz':
    log_start[c] = math.log((unigrams[c] + 1) / (total_chars + V))

# 2. Construir la celosía (trellis) para las 64 posiciones de tail_64 (índices 27..90)
m91_tail = M91[27:]
dbbi_tail = DBBI[27:]
assert len(m91_tail) == 64
assert len(dbbi_tail) == 64

posiciones_opciones = []
for k in range(64):
    m = ord(m91_tail[k]) - ord('A')
    d = ord(dbbi_tail[k]) - ord('a')
    opts = []
    for add in (0, 9, 18):
        if d + add < 26:
            p = (d + add - m) % 26
            opts.append(chr(p + ord('a')))
    posiciones_opciones.append(list(set(opts)))

# 3. Viterbi Forward
# Viterbi dp: en el paso t, para cada letra posible c, guardamos (max_log_prob, backpointer)
dp = [{}]
for c in posiciones_opciones[0]:
    dp[0][c] = (log_start[c], None)

for t in range(1, 64):
    curr_dp = {}
    for c2 in posiciones_opciones[t]:
        best_score = -float('inf')
        best_prev = None
        for c1, (prev_score, _) in dp[t-1].items():
            score = prev_score + log_trans[c1][c2]
            if score > best_score:
                best_score = score
                best_prev = c1
        curr_dp[c2] = (best_score, best_prev)
    dp.append(curr_dp)

# Backtracking del mejor camino
best_end_score = -float('inf')
best_end_char = None
for c, (score, _) in dp[-1].items():
    if score > best_end_score:
        best_end_score = score
        best_end_char = c

res_chars = [best_end_char]
for t in range(63, 0, -1):
    _, prev_c = dp[t][res_chars[-1]]
    res_chars.append(prev_c)
res_chars.reverse()

viterbi_result = "".join(res_chars)

print("=" * 80)
print("EXPERIMENTO 361: DES-PLEGADO VITERBI DE TAIL_64")
print("=" * 80)
print(f"Mejor secuencia global (Viterbi):")
print(f"  {viterbi_result}")
print(f"Score log-probabilidad: {best_end_score:.2f}")

# También mostramos los Top 5 caminos con beam search acotado
beam = [("", 0.0)]
for t in range(64):
    new_beam = []
    opts = posiciones_opciones[t]
    for prefix, score in beam:
        for c in opts:
            if t == 0:
                s = score + log_start[c]
            else:
                s = score + log_trans[prefix[-1]][c]
            new_beam.append((prefix + c, s))
    new_beam.sort(key=lambda x: x[1], reverse=True)
    beam = new_beam[:10]

print("\nTop 5 caminos por Beam Search (Bigramas en inglés):")
for idx, (path, score) in enumerate(beam[:5], 1):
    print(f"  {idx}. {path} (score: {score:.2f})")
print("=" * 80)

