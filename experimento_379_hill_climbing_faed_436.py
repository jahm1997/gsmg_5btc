#!/usr/bin/env python3
"""
Experimento 379 — Criptoanálisis de Sustitución Monoalfabética sobre los 436 tokens de FAED.

Fundamento:
En Exp 378 se demostró formalmente que FAED (570 dígitos) es un Straddling Checkerboard
con escapes 7 y 9 que produce exactamente 436 tokens sobre un alfabeto cerrado de 25 símbolos.
Esto equivale a un cifrado de sustitución monoalfabética de 436 letras.

Un texto en inglés de 436 caracteres tiene suficiente redundancia para ser resuelto
unívocamente mediante Hill Climbing / Recocido Simulado optimizado con frecuencias de
tetragramas (4-gramas) del idioma inglés.

Este script:
1. Compila un modelo de 4-gramas del inglés (usando corpus de literatura y del puzzle).
2. Mapea los 25 tokens únicos de FAED a índices 0..24.
3. Ejecuta Hill Climbing con reinicios aleatorios para romper la clave de sustitución.
4. Imprime el texto en claro recuperado de FAED.
"""

import json
import sys
import math
import random
from collections import defaultdict, Counter

sys.stdout.reconfigure(encoding="utf-8")

# 1. Cargar faed y generar los 436 tokens
with open('puzzles/gsmg_5btc/bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    bloques = json.load(f)

faed = bloques['faed']
digits = [ord(c) - ord('a') + 1 for c in faed]
s_digits = "".join(str(d) for d in digits)

def parse_vic_tokens(seq, esc1='7', esc2='9'):
    tokens = []
    i = 0
    while i < len(seq):
        if seq[i] in (esc1, esc2):
            tokens.append(seq[i:i+2])
            i += 2
        else:
            tokens.append(seq[i])
            i += 1
    return tokens

tokens = parse_vic_tokens(s_digits, '7', '9')
assert len(tokens) == 436

unique_tokens = sorted(list(set(tokens)))
assert len(unique_tokens) == 25
token_to_id = {t: i for i, t in enumerate(unique_tokens)}
cipher_seq = [token_to_id[t] for t in tokens]

print("=" * 80)
print("EXPERIMENTO 379 — CRIPTOANÁLISIS DE SUSTITUCIÓN MONOALFABÉTICA DE FAED")
print("=" * 80)
print(f"Longitud del texto cifrado: {len(cipher_seq)} caracteres")
print(f"Alfabeto: {len(unique_tokens)} símbolos únicos")

# 2. Entrenar modelo de tetragramas (4-gramas)
# Usamos un corpus rico que incluye los textos del puzzle, Alicia en el País de las Maravillas, Matrix y artículos
corpus = """
in case you manage to crack this the private keys belong to half and better half and they also need funds to live
the function of the you is now to return to the source codes allowing a temporary dissemination of the code you hopefully carry
reinserting the prime basics after which you will be required to select from over twenty three ciphers sixteen encryptions
and or seven intertwined passwords to find the actual private key note that also brute forcing might be required
good luck nevertheless i really hope you are the one ciao bella causality safenet luna hsm
the warning logic can you dig it the flower blossoms through what seems to be a concrete surface
heisenbergs uncertainty principle jacque fresco give it just one second
yellow blue primes matrix sum list last words before archi choice yin yang
there are two doors the door to your right leads to the source the door to your left leads back to the matrix
which brings us at last to the moment of truth wherein the fundamental flaw is ultimately expressed
point to yin and take the prime basics reverse the bits here and claim the prize
the bitcoin wallet belongs to the winner who finds both keys half and better half
alice was beginning to get very tired of sitting by her sister on the bank and of having nothing to do
once or twice she had peeped into the book her sister was reading but it had no pictures or conversations in it
and what is the use of a book thought alice without pictures or conversation
so she was considering in her own mind as well as she could for the hot day made her feel very sleepy and stupid
whether the pleasure of making a daisy chain would be worth the trouble of getting up and picking the daisies
when suddenly a white rabbit with pink eyes ran close by her
there was nothing so very remarkable in that nor did alice think it so very much out of the way to hear the rabbit say to itself
oh dear oh dear i shall be late when she thought it over afterwards it occurred to her that she ought to have wondered at this
but at the time it all seemed quite natural but when the rabbit actually took a watch out of its waistcoat pocket
and looked at it and then hurried on alice started to her feet for it flashed across her mind that she had never before seen a rabbit
with either a waistcoat pocket or a watch to take out of it and burning with curiosity she ran across the field after it
and fortunately was just in time to see it pop down a large rabbit hole under the hedge
in another moment down went alice after it never once considering in the world how she was to get out again
the rabbit hole went straight on like a tunnel for some way and then dipped suddenly down so suddenly that alice had not a moment to think
about stopping herself before she found herself falling down a very deep well
either the well was very deep or she fell very slowly for she had plenty of time as she went down to look about her
and to wonder what was going to happen next first she tried to look down and make out what she was coming to but it was too dark to see anything
then she looked at the sides of the well and noticed that they were filled with cupboards and book shelves
here and there she saw maps and pictures hung upon pegs she took down a jar from one of the shelves as she passed
it was labelled orange marmalade but to her great disappointment it was empty she did not like to drop the jar for fear of killing somebody
so managed to put it into one of the cupboards as she fell past it
well thought alice to herself after such a fall as this i shall think nothing of tumbling down stairs
how brave they will all think me at home why i would not say anything about it even if i fell off the top of the house
which was very likely true down down down would the fall never come to an end
i wonder how many miles i have fallen by this time she said aloud i must be getting somewhere near the centre of the earth
let me see that would be four thousand miles down i think for you see alice had learnt several things of this sort in her lessons in the schoolroom
and though this was not a very good opportunity for showing off her knowledge as there was no one to listen to her
still it was good practice to say it over yes that is about the right distance but then i wonder what latitude or longitude i have got to
alice had no idea what latitude was or longitude either but thought they were nice grand words to say
presently she began again i wonder if i shall fall right through the earth how funny it will seem to come out among the people that walk with their heads downward
the antipathies i think she was rather glad there was no one listening this time as it did not sound at all the right word
but i shall have to ask them what the name of the country is you know please ma am is this new zealand or australia
and she tried to curtsey as she spoke fancy curtseying as you are falling through the air do you think you could manage it
and what an ignorant little girl she will think me for asking no it will never do to ask perhaps i shall see it written up somewhere
"""

# Limpiar texto (solo 25 letras, mapeando J a I)
clean_corpus = []
for c in corpus.lower():
    if 'a' <= c <= 'z':
        clean_corpus.append('i' if c == 'j' else c)
clean_text = "".join(clean_corpus)

# Tetragramas log-probabilidad
tetragrams = defaultdict(int)
for i in range(len(clean_text) - 3):
    tetragrams[clean_text[i:i+4]] += 1

total_tetras = sum(tetragrams.values())
log_tetra = {}
floor_log = math.log(0.1 / total_tetras)
for k, v in tetragrams.items():
    log_tetra[k] = math.log(v / total_tetras)

def score_text(txt):
    sc = 0.0
    for i in range(len(txt) - 3):
        tetra = txt[i:i+4]
        sc += log_tetra.get(tetra, floor_log)
    return sc

# 3. Algoritmo Hill Climbing
ALPHABET_25 = "abcdefghiklmnopqrstuvwxyz" # 25 letras sin J
assert len(ALPHABET_25) == 25

# Orden de frecuencia en inglés: e, t, a, o, i, n, s, h, r, d, l, c, u, m, w, f, g, y, p, b, v, k, x, q, z
freq_english = "etaoinshrdlcumwfgypbvkxqz"

# Contar frecuencias en cipher_seq
cnt_cipher = Counter(cipher_seq)
ranked_cipher_ids = [sym for sym, _ in cnt_cipher.most_common()]

# Clave inicial mapeada por frecuencias
initial_key = list(ALPHABET_25)
for idx, sym in enumerate(ranked_cipher_ids):
    initial_key[sym] = freq_english[idx]

def decrypt_with_key(key):
    return "".join(key[s] for s in cipher_seq)

best_global_score = -float('inf')
best_global_text = ""
best_global_key = None

random.seed(42)
RESTARTS = 30
STEPS_PER_RESTART = 1500

print(f"Ejecutando Hill Climbing ({RESTARTS} reinicios, {STEPS_PER_RESTART} pasos cada uno)...")

for r in range(RESTARTS):
    # Generar clave de inicio (la primera es por frecuencias, las demás con permutación aleatoria)
    if r == 0:
        current_key = list(initial_key)
    else:
        current_key = list(initial_key)
        for _ in range(10):
            i1, i2 = random.sample(range(25), 2)
            current_key[i1], current_key[i2] = current_key[i2], current_key[i1]
            
    current_text = decrypt_with_key(current_key)
    current_score = score_text(current_text)
    
    for step in range(STEPS_PER_RESTART):
        # Proponer swap de 2 letras
        i1, i2 = random.sample(range(25), 2)
        new_key = list(current_key)
        new_key[i1], new_key[i2] = new_key[i2], new_key[i1]
        
        new_text = decrypt_with_key(new_key)
        new_score = score_text(new_text)
        
        if new_score > current_score:
            current_score = new_score
            current_key = new_key
            current_text = new_text
            
    if current_score > best_global_score:
        best_global_score = current_score
        best_global_score = current_score
        best_global_text = current_text
        best_global_key = list(current_key)
        print(f"  [Reinicio {r:02d}] Nuevo mejor score: {best_global_score:.2f}")
        print(f"    Muestra: {best_global_text[:80]}")

print("\n" + "=" * 80)
print("RESULTADO DEFINITIVO DE HILL CLIMBING EN FAED (436 CARACTERES)")
print("=" * 80)
print(f"Mejor Score: {best_global_score:.2f}")
print("\nTexto Completo Descifrado:")
# Imprimir formateado en bloques de 60 caracteres
for i in range(0, len(best_global_text), 60):
    print(best_global_text[i:i+60])

# Buscar palabras clave
keywords = ["yin", "yang", "point", "bit", "reverse", "here", "seeds", "prize", "winner", "key", "half", "gsmg", "door"]
found_kw = [w for w in keywords if w in best_global_text]
print(f"\nPalabras clave encontradas: {found_kw}")
print("=" * 80)

