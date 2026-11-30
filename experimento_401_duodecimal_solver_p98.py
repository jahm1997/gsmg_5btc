# experimento_401_duodecimal_solver_p98.py
import sys
import random
import math
from collections import Counter

P_98 = "hgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbceecfbfgfhge"

def to_digits(s):
    return [ord(c) - ord('a') + 1 for c in s]

def tokenize_vic(digits, esc1=7, esc2=9):
    tokens = []
    i = 0
    while i < len(digits):
        d = digits[i]
        if d in (esc1, esc2):
            if i + 1 < len(digits):
                tokens.append((d, digits[i+1]))
                i += 2
            else:
                tokens.append((d, None))
                i += 1
        else:
            tokens.append((d,))
            i += 1
    return tokens

tokens = tokenize_vic(to_digits(P_98))
distinct = sorted(list(set(tokens)), key=lambda x: -tokens.count(x))
assert len(distinct) == 12

# Bigramas de ingles estandar para scoring
COMMON_BIGRAMS = {
    "th": 3.56, "he": 3.07, "in": 2.43, "er": 2.05, "an": 1.99, "re": 1.85, "on": 1.76, "at": 1.49,
    "en": 1.45, "nd": 1.35, "ti": 1.34, "es": 1.34, "or": 1.28, "te": 1.20, "of": 1.17, "ed": 1.17,
    "is": 1.13, "it": 1.12, "al": 1.09, "ar": 1.07, "st": 1.05, "to": 1.05, "nt": 1.04, "ng": 0.95,
    "se": 0.93, "ha": 0.93, "as": 0.87, "ou": 0.87, "io": 0.83, "le": 0.83, "ve": 0.83, "co": 0.79,
    "me": 0.79, "de": 0.76, "hi": 0.76, "ri": 0.73, "ro": 0.73, "ic": 0.70, "ne": 0.69, "ea": 0.69,
    "ra": 0.69, "ce": 0.65, "li": 0.62, "ch": 0.60, "ll": 0.58, "be": 0.58, "ma": 0.57, "si": 0.55,
    "om": 0.55, "ur": 0.54, " e": 4.0, " t": 3.5, " a": 3.0, " o": 2.5, " s": 2.5, " w": 2.0, " b": 2.0,
    "e ": 4.0, "s ": 3.5, "d ": 3.0, "t ": 3.0, "n ": 2.5, "r ": 2.5, "y ": 2.5, "f ": 2.0, "g ": 2.0
}

# Evaluemos pares empezando en offset 0 y offset 1
def score_text(txt):
    score = 0.0
    for i in range(len(txt) - 1):
        bg = txt[i:i+2].lower()
        if bg in COMMON_BIGRAMS:
            score += COMMON_BIGRAMS[bg]
        elif txt[i].isalnum() and txt[i+1].isalnum():
            score += 0.05
        elif txt[i] == ' ' or txt[i+1] == ' ':
            score += 0.1
        else:
            score -= 1.0
    return score

def solve_offset(offset, iters=100000):
    pairs = [(tokens[i], tokens[i+1]) for i in range(offset, len(tokens)-1, 2)]
    print(f"\n--- OPTIMIZANDO OFFSET {offset} ({len(pairs)} pares) ---")
    
    # Asignacion inicial: permutacion aleatoria de [0..11]
    best_perm = list(range(12))
    best_score = -1e9
    best_text = ""

    # Probamos varios reinicios aleatorios
    for restart in range(10):
        perm = list(range(12))
        random.shuffle(perm)
        mapping = {distinct[i]: perm[i] for i in range(12)}
        
        # Calcular score inicial
        cur_chars = []
        for p in pairs:
            val = mapping[p[0]] * 12 + mapping[p[1]]
            cur_chars.append(chr(val) if 32 <= val <= 126 else chr(val % 95 + 32))
        cur_score = score_text("".join(cur_chars))
        
        # Simulated Annealing
        temp = 10.0
        alpha = 0.9995
        for step in range(iters // 10):
            i1, i2 = random.sample(range(12), 2)
            perm[i1], perm[i2] = perm[i2], perm[i1]
            mapping = {distinct[i]: perm[i] for i in range(12)}
            
            chars = []
            printable_count = 0
            for p in pairs:
                val = mapping[p[0]] * 12 + mapping[p[1]]
                if 32 <= val <= 126:
                    chars.append(chr(val))
                    printable_count += 1
                else:
                    chars.append('?')
            
            score = score_text("".join(chars)) + printable_count * 0.5
            delta = score - cur_score
            
            if delta > 0 or math.exp(delta / max(temp, 1e-4)) > random.random():
                cur_score = score
                if cur_score > best_score:
                    best_score = cur_score
                    best_perm = list(perm)
                    best_text = "".join(chars)
            else:
                perm[i1], perm[i2] = perm[i2], perm[i1] # revertir
                
            temp *= alpha
            
        print(f"Restart {restart}: Best score = {best_score:.2f} | Text: {best_text}")

    print(f"Optimo Offset {offset}: Score = {best_score:.2f}")
    print(f"Texto decodificado: {best_text}")
    return best_text, best_score

solve_offset(0)
solve_offset(1)

