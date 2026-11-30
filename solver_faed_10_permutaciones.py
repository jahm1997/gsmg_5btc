import json
import itertools
import time
from collections import Counter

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

# 15 PINNED TOKENS:
pinned = {
    'a': 'R', 'b': 'T', 'c': 'N', 'd': 'O', 'e': 'H', 'f': 'I', 'h': 'E',
    'ge': 'Y', 'ic': 'B', 'gd': 'K', 'gg': 'W', 'gh': 'V', 'ie': 'F',
    'ii': 'A', 'ig': 'D'
}

# The 10 remaining tokens:
remaining_tokens = ['ga', 'gb', 'gc', 'gf', 'gi', 'ia', 'ib', 'id', 'if', 'ih']

# The 10 remaining letters:
remaining_letters = ['C', 'G', 'L', 'M', 'P', 'Q', 'S', 'U', 'X', 'Z']

print(f"Tokens fijos (15): {pinned}")
print(f"Tokens variables (10): {remaining_tokens}")
print(f"Letras variables (10): {remaining_letters}")

# Target English words to score
TARGET_WORDS = [
    "THE", "AND", "YOU", "FOR", "NOT", "WITH", "THIS", "BUT", "FROM", "HAVE",
    "WILL", "ALL", "THERE", "WHAT", "WHEN", "MAKE", "CAN", "TIME", "JUST", "KNOW",
    "INTO", "YOUR", "SOME", "COULD", "THEM", "SEE", "OTHER", "THAN", "THEN", "ONLY",
    "COME", "ITS", "OVER", "THINK", "ALSO", "BACK", "AFTER", "HOW", "OUR", "WORK",
    "FIRST", "WELL", "WAY", "EVEN", "NEW", "WANT", "ANY", "GIVE", "MOST", "YIN",
    "YANG", "SALVATION", "RABBIT", "MATRIX", "COSMIC", "DUALITY", "PRIME", "SECRET",
    "PRIVATE", "KEY", "BITCOIN", "CHOICE", "FREE", "REVERSE", "BIT", "HERE", "LAST",
    "COMMAND", "HINT", "NOTE", "ENTER", "HALF", "BETTER", "DOOR", "ANOTHER"
]

COMMON_TRIGRAMS = {
    "THE": 35, "AND": 25, "ING": 22, "ENT": 18, "ION": 17, "HER": 16, "FOR": 15,
    "THA": 14, "NTH": 14, "INT": 13, "ERE": 13, "TIO": 12, "TER": 12, "EST": 11,
    "ERS": 11, "ATI": 11, "HAT": 11, "ATE": 10, "ALL": 10, "ETH": 10, "HES": 9,
    "VER": 9, "HIS": 9, "OFT": 8, "ITH": 8, "WIT": 8, "THI": 8, "WAS": 7, "YOU": 15
}

def score_fast(text):
    s = 0
    for w in TARGET_WORDS:
        c = text.count(w)
        if c > 0:
            s += c * len(w) * 10
    for tg, v in COMMON_TRIGRAMS.items():
        if tg in text:
            s += text.count(tg) * v
    return s

# Pre-convert tokens: if pinned -> replace with letter, if variable -> store index 0..9
pattern = []
for t in tokens:
    if t in pinned:
        pattern.append(pinned[t])
    else:
        var_idx = remaining_tokens.index(t)
        pattern.append(var_idx)

print(f"Patrón compilado: {len(pattern)} elementos.")

# Sample hill-climbing over 10! space
import random

best_score = -1
best_text = ""
best_perm = None

print("Buscando la permutación óptima de las 10 letras restantes...")
t0 = time.time()

# 50 restarts of local search over the 10! space
for r in range(50):
    current_perm = list(remaining_letters)
    random.shuffle(current_perm)
    
    # build text
    chars = [current_perm[item] if isinstance(item, int) else item for item in pattern]
    current_text = "".join(chars)
    current_score = score_fast(current_text)
    
    # Local swaps
    improved = True
    while improved:
        improved = False
        for i in range(10):
            for j in range(i + 1, 10):
                current_perm[i], current_perm[j] = current_perm[j], current_perm[i]
                chars = [current_perm[item] if isinstance(item, int) else item for item in pattern]
                cand_text = "".join(chars)
                cand_score = score_fast(cand_text)
                if cand_score > current_score:
                    current_score = cand_score
                    current_text = cand_text
                    improved = True
                    break
                else:
                    current_perm[i], current_perm[j] = current_perm[j], current_perm[i]
            if improved: break
            
    if current_score > best_score:
        best_score = current_score
        best_score_perm = list(current_perm)
        best_text = current_text
        print(f"[{r+1:02d}/50] Nuevo Récord Score={best_score}!")
        print(f"  Muestra: {best_text[:80]}...\n")

t1 = time.time()
print("=" * 75)
print(f"BÚSQUEDA FINALIZADA en {t1-t0:.2f}s | Mejor Score: {best_score}")
print(f"Texto Descifrado Completo (436 chars):\n{best_text}")

# Detailed words in best_text
print("\n--- Palabras encontradas en el texto descifrado ---")
for w in TARGET_WORDS:
    idx = 0
    found = []
    while True:
        pos = best_text.find(w, idx)
        if pos == -1: break
        found.append(pos)
        idx = pos + 1
    if found:
        print(f"  '{w}': {len(found)} ocurrencias en {found}")

# Save to file
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/faed_texto_descifrado_final.txt', 'w') as f:
    f.write(best_text)

