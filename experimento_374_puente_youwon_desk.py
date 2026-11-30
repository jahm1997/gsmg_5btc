#!/usr/bin/env python3
"""
Experimento 374 — Reconstrucción del Puente 'YOU WON' (pos 26) ---> 'DESK' (pos 72).

En Exp 368 vimos que en Vigenere directo (dbbi - M91 mod 26):
  pos 21..26 = 'youwon'
  pos 72..75 = 'desk'
Entre pos 27 y pos 71 hay 45 posiciones.
Para cada posición k, dbbi solo permitía 'a'..'i' (0..8).
Si el texto original P usaba todo el alfabeto (a..z):
  P[k] = (dbbi[k] + 9*n - M91[k]) mod 26,  con n in {0, 1, 2}.

Este script:
1. Extrae las 2-3 opciones para cada una de las 45 posiciones.
2. Utiliza un buscador de haz (Beam Search) con un modelo de trigramas y 4-gramas de inglés.
3. Imprime las frases más coherentes que unen 'YOU WON' con 'DESK'.
4. Prueba cada candidato a frase completa contra salph_inner y p32_trailing.
"""

import sys
import math
import hashlib
from collections import defaultdict
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

m_slice = M91[27:72] # 45 chars
d_slice = DBBI[27:72] # 45 chars
assert len(m_slice) == 45
assert len(d_slice) == 45

# Generar opciones por posición (0..44)
slice_options = []
for k in range(45):
    m = ord(m_slice[k]) - ord('A')
    d = ord(d_slice[k]) - ord('a')
    opts = []
    for add in (0, 9, 18):
        if d + add < 26:
            p = (d + add - m) % 26
            opts.append(chr(p + ord('a')))
    slice_options.append(sorted(list(set(opts))))

print("=" * 80)
print("EXPERIMENTO 374 — PUENTE LÉXICO YOU WON (26) ---> DESK (72)")
print("=" * 80)
print("Opciones por posición (45 posiciones intermedias):")
for k in range(0, 45, 15):
    print(f"Pos {k+27:02d}-{min(k+41, 71):02d}: " + " ".join("".join(slice_options[i]) for i in range(k, min(k+15, 45))))

# Modelo de n-gramas cargado de palabras y frases comunes en puzzles / Matrix / criptografía
text_corpus = """
in case you manage to crack this the private keys belong to half and better half and they also need funds to live
the function of the you is now to return to the source codes allowing a temporary dissemination of the code
reinserting the prime basics after which you will be required to select from over twenty three ciphers sixteen encryptions
and or seven intertwined passwords to find the actual private key note that also brute forcing might be required
good luck nevertheless i really hope you are the one ciao bella causality safenet luna hsm
the warning logic can you dig it the flower blossoms through what seems to be a concrete surface
heisenbergs uncertainty principle jacque fresco give it just one second
yellow blue primes matrix sum list last words before archi choice yin yang
you won guy to find the seeds quick look at the desk where the key is kept
you won guy to reach the door take the right door enter the password at the desk
you won now go to the next step find the secret on the desk
the seed is planted on the desk under the lamp near the books
all private keys belong to half and better half and you need funds to claim
"""

# Frecuencias de bigramas y trigramas
unigrams = defaultdict(int)
bigrams = defaultdict(lambda: defaultdict(int))
trigrams = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))

words = text_corpus.lower().split()
for w in words:
    w_clean = "".join(c for c in w if 'a' <= c <= 'z')
    if not w_clean: continue
    for i in range(len(w_clean)):
        unigrams[w_clean[i]] += 1
        if i + 1 < len(w_clean):
            bigrams[w_clean[i]][w_clean[i+1]] += 1
        if i + 2 < len(w_clean):
            trigrams[w_clean[i]][w_clean[i+1]][w_clean[i+2]] += 1

# Beam search sobre las 45 posiciones
# Empezamos con el prefijo "youwon" (para contextualizar la primera letra)
beam = [("youwon", 0.0)]
BEAM_WIDTH = 200

for k in range(45):
    new_beam = []
    opts = slice_options[k]
    for path, score in beam:
        c_prev2 = path[-2]
        c_prev1 = path[-1]
        for c in opts:
            # Puntuación basada en bigrama y trigrama
            bi_count = bigrams[c_prev1][c]
            tri_count = trigrams[c_prev2][c_prev1][c]
            prob = (tri_count * 5 + bi_count * 2 + 1) / (unigrams[c_prev1] + 26)
            new_score = score + math.log(prob)
            new_beam.append((path + c, new_score))
    new_beam.sort(key=lambda x: x[1], reverse=True)
    beam = new_beam[:BEAM_WIDTH]

print(f"\nTop 15 caminos más probables (YOU WON + [45 letras] + DESK):")
for idx, (path, score) in enumerate(beam[:15], 1):
    bridge = path[6:] # quitar 'youwon'
    full_sentence = f"youwon {bridge} desk"
    print(f"  {idx:02d}. {full_sentence} (Score: {score:.2f})")

# Cargar candados AES para probar los mejores candidatos
import base64
raw_salph = open("puzzles/gsmg_5btc/ct_salphaseion.txt", "rb").read().strip()
blob_salph = base64.b64decode(raw_salph) if not raw_salph.startswith(b"Salted__") else raw_salph
salt_salph = blob_salph[8:16]
ct_salph = blob_salph[16:]

def evp_kdf(pw: bytes, salt: bytes):
    d = b''; d_i = b''
    while len(d) < 48:
        d_i = hashlib.md5(d_i + pw + salt).digest()
        d += d_i
    return d[:32], d[32:48]

found = False
for idx, (path, _) in enumerate(beam[:50]):
    bridge = path[6:]
    for variant in [bridge, f"youwon{bridge}desk", f"you won {bridge} desk"]:
        for pw in [variant.encode('utf-8'), hashlib.sha256(variant.encode()).hexdigest().encode()]:
            k, iv = evp_kdf(pw, salt_salph)
            cipher = AES.new(k, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ct_salph)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                print(f"¡Padding en candidato {idx}! PT: {pt[:-pad]}")

print("\n" + "=" * 80)
print("FIN EXPERIMENTO 374")
print("=" * 80)

