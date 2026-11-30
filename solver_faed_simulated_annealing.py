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
print(f"Total tokens: {len(tokens)} | Tokens únicos: {len(unique_tokens)}")

# 2. Build N-gram language model from walkthrough and markdown corpus
corpus_files = [
    'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md',
    'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/TABLA_MAESTRA_MANIOBRA_GSMG.md',
    'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md'
]

corpus_text = ""
for cp in corpus_files:
    try:
        with open(cp, 'r', encoding='utf-8', errors='ignore') as f:
            corpus_text += " " + f.read().upper()
    except Exception:
        pass

# Add standard english words & puzzle keywords
PUZZLE_KEYWORDS = [
    "THE MATRIX HAS YOU", "FOLLOW THE WHITE RABBIT", "THE SEED IS PLANTED",
    "THE FLOWER BLOSSOMS THROUGH WHAT SEEMS TO BE A CONCRETE SURFACE",
    "YELLOW HAS A NUMBER AND SO DOES BLUE", "ROSES ARE WHITE BUT OFTEN RED",
    "OUR FIRST HINT IS YOUR LAST COMMAND", "CAUSALITY SAFENET LUNA HSM",
    "POINT TO YIN", "YIN AND YANG", "COSMIC DUALITY", "SALVATION", "SALPHASEION",
    "HALF AND BETTER HALF", "LAST WORDS BEFORE ARCHI CHOICE", "MATRIX SUM LIST",
    "YELLOW BLUE PRIMES", "BIT HERE REVERSE", "SOVIET CIPHER", "STRADDLING CHECKERBOARD",
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "AND THEY ALSO NEED FUNDS TO LIVE", "THIS PASSWORD", "ENTER", "DELETE"
]
for pk in PUZZLE_KEYWORDS:
    corpus_text += (" " + pk) * 50

# Extract clean words
words = re.findall(r'[A-Z]{2,}', corpus_text)
print(f"Palabras en corpus de entrenamiento: {len(words)}")

# Trigram log-probabilities
trigram_counts = defaultdict(int)
bigram_counts = defaultdict(int)
total_trigrams = 0

for w in words:
    for j in range(len(w) - 2):
        tg = w[j:j+3]
        trigram_counts[tg] += 1
        total_trigrams += 1
    for j in range(len(w) - 1):
        bg = w[j:j+2]
        bigram_counts[bg] += 1

log_tg = {}
floor_val = math.log10(0.1 / (total_trigrams + 26**3))
for tg, cnt in trigram_counts.items():
    log_tg[tg] = math.log10((cnt + 1.0) / (total_trigrams + 26**3))

def score_trigrams(text):
    s = 0.0
    for j in range(len(text) - 2):
        tg = text[j:j+3]
        s += log_tg.get(tg, floor_val)
    return s

# English alphabet 25 letters (omitting J)
ALPHABET_25 = list("ABCDEFGHIKLMNOPQRSTUVWXYZ")

# Anchors from verified manual discoveries:
# SOVIET: tokens 228..233: ih=S, d=O, gh=V, f=I, h=E, b=T
# POINT TO YIN: tokens 119..127: ga=P, d=O, f=I, b=T, d=O, ia=SPACE, ge=Y, f=I, c=N
# EVEN: tokens 224..227: h=E, gh=V, h=E, c=N
ANCHORS = {
    'h': 'E',
    'b': 'T',
    'd': 'O',
    'f': 'I',
    'c': 'N',
    'gh': 'V',
    'ih': 'S',
    'ga': 'P',
    'ge': 'Y'
}

print(f"Anclas fijadas ({len(ANCHORS)}): {ANCHORS}")

# Filter remaining tokens and remaining letters
fixed_tokens = list(ANCHORS.keys())
fixed_letters = list(ANCHORS.values())

free_tokens = [t for t in unique_tokens if t not in ANCHORS]
free_letters = [l for l in ALPHABET_25 if l not in fixed_letters]

print(f"Tokens libres ({len(free_tokens)}): {free_tokens}")
print(f"Letras libres ({len(free_letters)}): {free_letters}")

# Precompute token index representation for fast decoding
token_indices = []
for t in tokens:
    if t in ANCHORS:
        token_indices.append(ANCHORS[t])
    else:
        token_indices.append(free_tokens.index(t))

def decode_fast(perm):
    chars = [perm[item] if isinstance(item, int) else item for item in token_indices]
    return "".join(chars)

# Simulated Annealing
def run_simulated_annealing(num_restarts=20, steps_per_restart=4000):
    best_overall_score = -1e9
    best_overall_perm = None
    best_overall_text = ""

    t0 = time.time()
    for restart in range(num_restarts):
        current_perm = list(free_letters)
        random.shuffle(current_perm)
        current_text = decode_fast(current_perm)
        current_score = score_trigrams(current_text)

        T = 20.0
        T_min = 0.05
        cooling = 0.998

        step = 0
        while T > T_min and step < steps_per_restart:
            step += 1
            # Swap two random letters in free_perm
            i1 = random.randint(0, len(free_letters) - 1)
            i2 = random.randint(0, len(free_letters) - 1)
            while i2 == i1:
                i2 = random.randint(0, len(free_letters) - 1)

            current_perm[i1], current_perm[i2] = current_perm[i2], current_perm[i1]
            cand_text = decode_fast(current_perm)
            cand_score = score_trigrams(cand_text)

            delta = cand_score - current_score
            if delta > 0 or math.exp(delta / T) > random.random():
                current_score = cand_score
            else:
                # Revert
                current_perm[i1], current_perm[i2] = current_perm[i2], current_perm[i1]

            T *= cooling

        if current_score > best_overall_score:
            best_overall_score = current_score
            best_overall_perm = list(current_perm)
            best_overall_text = decode_fast(best_overall_perm)
            print(f"[{restart+1:02d}/{num_restarts}] Nuevo Récord Score={best_overall_score:.1f}")
            print(f"  Muestra (1-90): {best_overall_text[:90]}")
            print(f"  Muestra (115-160): {best_overall_text[115:160]}")
            print(f"  Muestra (215-260): {best_overall_text[215:260]}\n")

    t1 = time.time()
    print("=" * 80)
    print(f"BÚSQUEDA COMPLETADA EN {t1-t0:.2f}s | Mejor Score: {best_overall_score:.1f}")
    
    # Complete mapping
    full_mapping = dict(ANCHORS)
    for tok, letter in zip(free_tokens, best_overall_perm):
        full_mapping[tok] = letter
        
    print("\nTABLERO VIC COMPLETO OBTENIDO:")
    for tok in sorted(full_mapping.keys()):
        print(f"  {tok:3s} -> {full_mapping[tok]}")

    print("\nTEXTO PLANO DESCIFRADO COMPLETO (436 caracteres):")
    print(best_overall_text)
    
    # Save results
    with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/faed_vic_annealing_best.txt', 'w') as f:
        f.write(best_overall_text)

if __name__ == '__main__':
    run_simulated_annealing(num_restarts=25, steps_per_restart=5000)

