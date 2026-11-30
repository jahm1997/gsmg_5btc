import json
import itertools
import time
import math
import re
from collections import defaultdict

d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
dbbi = d['dbbi']
assert len(dbbi) == 91

# Unique letters in dbbi
letters_dbbi = sorted(list(set(dbbi)))
assert letters_dbbi == ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i']
print(f"Letras en dbbi: {letters_dbbi}")

# Precompute letter indices in dbbi
indices = [letters_dbbi.index(ch) for ch in dbbi]

# Load walkthrough words and build trigram model
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8') as f:
    text = f.read().upper()

words = re.findall(r'[A-Z]{2,}', text)
trigram_counts = defaultdict(int)
total_tg = 0
for w in words:
    for j in range(len(w)-2):
        tg = w[j:j+3]
        trigram_counts[tg] += 1
        total_tg += 1

floor_val = math.log10(0.01 / (total_tg + 26**3))
log_tg = {tg: math.log10((cnt + 1.0) / (total_tg + 26**3)) for tg, cnt in trigram_counts.items()}

# Common 9-letter subsets of English
# The top 9 letters in English are: E, T, A, O, I, N, S, H, R
TARGET_9 = list("ETAOINSHR")

print(f"Evaluando las 9! = {math.factorial(9):,} permutaciones de {TARGET_9} sobre dbbi...")

best_score = -1e9
best_perm = None
best_text = ""

t0 = time.time()
tested = 0

for perm in itertools.permutations(TARGET_9):
    tested += 1
    # fast decode
    chars = [perm[idx] for idx in indices]
    pt = "".join(chars)
    
    # score
    score = sum(log_tg.get(pt[j:j+3], floor_val) for j in range(len(pt)-2))
    
    if score > best_score:
        best_score = score
        best_perm = perm
        best_text = pt
        print(f"[{tested:,}] Nuevo Récord Score={best_score:.1f}")
        print(f"  Mapeo: {dict(zip(letters_dbbi, best_perm))}")
        print(f"  Texto: {best_text[:60]}...\n")

t1 = time.time()
print("="*80)
print(f"BÚSQUEDA EXHAUSTIVA DE 362,880 PERMUTACIONES COMPLETADA EN {t1-t0:.2f}s!")
print(f"Mejor Score: {best_score:.1f}")
print(f"Mapeo Óptimo: {dict(zip(letters_dbbi, best_perm))}")
print(f"Texto Completo Descifrado (91 chars):\n{best_text}")

# Check 13x7 format
print("\nMatriz 13x7 descifrada:")
for r in range(13):
    print(f"Fila {r:2d}: " + best_text[r*7 : (r+1)*7])

