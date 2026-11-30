import json
import random
import math
import time
import re
from collections import defaultdict

# 1. Load faed
d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
faed = d['faed']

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

unique_tokens = sorted(list(set(tokens)))
assert len(unique_tokens) == 25

# 2. 10 Pinned tokens
PINNED = {
    'h': 'E',
    'a': 'R',
    'd': 'O',
    'e': 'H',
    'c': 'N',
    'b': 'T',
    'f': 'I',
    'gh': 'V',
    'ih': 'S',
    'ie': 'F'
}

ALPHABET_25 = list("ABCDEFGHIKLMNOPQRSTUVWXYZ")
pinned_letters = set(PINNED.values())
free_tokens = [t for t in unique_tokens if t not in PINNED]
free_letters = [l for l in ALPHABET_25 if l not in pinned_letters]

print(f"Tokens anclados (10): {PINNED}")
print(f"Tokens libres (15): {free_tokens}")
print(f"Letras libres (15): {free_letters}")

# 3. Build comprehensive dictionary of English words
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8') as f:
    text = f.read().upper()

all_words = set(re.findall(r'[A-Z]{2,}', text))
COMMON_VOCAB = [
    'THE', 'AND', 'FOR', 'ARE', 'BUT', 'NOT', 'YOU', 'ALL', 'ANY', 'CAN', 'HAD', 'HER',
    'WAS', 'ONE', 'OUR', 'OUT', 'DAY', 'GET', 'HAS', 'HIM', 'HIS', 'HOW', 'MAN', 'NEW',
    'NOW', 'OLD', 'SEE', 'TWO', 'WAY', 'WHO', 'BOY', 'DID', 'ITS', 'LET', 'PUT', 'SAY',
    'SHE', 'TOO', 'USE', 'THAT', 'WITH', 'HAVE', 'THIS', 'WILL', 'YOUR', 'FROM', 'THEY',
    'KNOW', 'WANT', 'BEEN', 'GOOD', 'MUCH', 'SOME', 'TIME', 'VERY', 'WHEN', 'COME', 'HERE',
    'JUST', 'LIKE', 'LONG', 'MAKE', 'MANY', 'MORE', 'ONLY', 'OVER', 'SUCH', 'TAKE', 'THAN',
    'THEM', 'WELL', 'WERE', 'POINT', 'YIN', 'YANG', 'BLACK', 'WHITE', 'BLUE', 'YELLOW',
    'FIRST', 'LAST', 'WHICH', 'WHERE', 'THERE', 'THEIR', 'AFTER', 'OTHER', 'RIGHT', 'THINK',
    'PRIME', 'ORDER', 'MATRIX', 'SECRET', 'CHOICE', 'REVERSE', 'SOVIET', 'CIPHER', 'BLOCK',
    'ENTER', 'SOLVE', 'COSMIC', 'RABBIT', 'NEVER', 'ALWAYS', 'SECOND', 'NUMBER', 'EQUAL',
    'LOOK', 'FIND', 'SEEK', 'BEFORE', 'BEHIND', 'ABOVE', 'BELOW', 'BETWEEN', 'UNDER',
    'HALF', 'BETTER', 'PRIVATE', 'KEY', 'KEYS', 'BELONG', 'MANAGE', 'CRACK', 'FUNDS', 'LIVE',
    'NEED', 'SEED', 'PLANTED', 'FLOWER', 'BLOSSOMS', 'CONCRETE', 'SURFACE', 'ROSE', 'ROSES',
    'RED', 'ARCHI', 'ARCHITECT', 'PASSPHRASE', 'PASSWORD', 'BITCOIN', 'BIT', 'BITS',
    'DUALITY', 'SALVATION', 'SALPHASEION', 'REACHED', 'TRINITY', 'NEO', 'MORPHEUS'
]
all_words.update(COMMON_VOCAB)
# Filter words to length >= 3
dict_words = [w for w in all_words if len(w) >= 3 and all(c in ALPHABET_25 for c in w)]
print(f"Diccionario cargado con {len(dict_words)} palabras clave.")

# Precompile pattern
token_indices = []
for t in tokens:
    if t in PINNED:
        token_indices.append(PINNED[t])
    else:
        token_indices.append(free_tokens.index(t))

def decode_perm(perm):
    return "".join([perm[item] if isinstance(item, int) else item for item in token_indices])

# High-speed scoring: Word matching + Common Bigrams/Trigrams
COMMON_TRIGRAMS = {
    "THE": 50, "AND": 40, "ING": 35, "ENT": 30, "ION": 30, "HER": 28, "FOR": 25,
    "THA": 25, "NTH": 25, "INT": 22, "ERE": 22, "TIO": 20, "TER": 20, "EST": 18,
    "ERS": 18, "ATI": 18, "HAT": 18, "ATE": 16, "ALL": 16, "ETH": 16, "HES": 15,
    "VER": 15, "HIS": 15, "OFT": 14, "ITH": 14, "WIT": 14, "THI": 14, "WAS": 12,
    "YOU": 30, "OIN": 25, "POI": 25, "YIN": 35, "YAN": 35, "SOV": 35, "OVI": 35,
    "VIE": 35, "IET": 35, "REV": 30, "EVE": 25, "ERS": 25, "RAB": 30, "BIT": 30
}

def fast_score(text):
    score = 0
    # Trigrams
    for j in range(len(text) - 2):
        tg = text[j:j+3]
        if tg in COMMON_TRIGRAMS:
            score += COMMON_TRIGRAMS[tg]
    # Word matches
    for w in COMMON_VOCAB:
        c = text.count(w)
        if c > 0:
            score += c * len(w) * 15
    return score

# Optimized Annealing
best_overall_score = -1
best_overall_perm = None
best_overall_text = ""

t0 = time.time()
NUM_RESTARTS = 60
STEPS = 6000

for r in range(NUM_RESTARTS):
    current_perm = list(free_letters)
    random.shuffle(current_perm)
    current_text = decode_perm(current_perm)
    current_score = fast_score(current_text)

    T = 30.0
    T_min = 0.1
    cooling = 0.9985

    for s in range(STEPS):
        i1 = random.randint(0, 14)
        i2 = random.randint(0, 14)
        while i2 == i1:
            i2 = random.randint(0, 14)

        current_perm[i1], current_perm[i2] = current_perm[i2], current_perm[i1]
        cand_text = decode_perm(current_perm)
        cand_score = fast_score(cand_text)

        delta = cand_score - current_score
        if delta > 0 or math.exp(delta / T) > random.random():
            current_score = cand_score
        else:
            current_perm[i1], current_perm[i2] = current_perm[i2], current_perm[i1]

        T *= cooling
        if T < T_min:
            break

    if current_score > best_overall_score:
        best_overall_score = current_score
        best_overall_perm = list(current_perm)
        best_overall_text = decode_perm(best_overall_perm)
        print(f"[{r+1:02d}/{NUM_RESTARTS}] NUEVO RÉCORD Score={best_overall_score}!")
        print(f"  (000..060): {best_overall_text[:60]}")
        print(f"  (110..170): {best_overall_text[110:170]}")
        print(f"  (210..270): {best_overall_text[210:270]}\n")

t1 = time.time()
print("=" * 80)
print(f"OPTIMIZACIÓN FINALIZADA EN {t1-t0:.2f}s | Score Máximo: {best_overall_score}")

full_mapping = dict(PINNED)
for tok, let in zip(free_tokens, best_overall_perm):
    full_mapping[tok] = let

print("\nMAPEO COMPLETO DEL TABLERO VIC (25 TOKENS):")
for tok in sorted(full_mapping.keys()):
    print(f"  {tok:3s} -> {full_mapping[tok]}")

print("\nTEXTO DESCIFRADO COMPLETO (436 caracteres):")
print(best_overall_text)

# Save
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/faed_texto_master_resuelto.txt', 'w') as f:
    f.write(best_overall_text)

