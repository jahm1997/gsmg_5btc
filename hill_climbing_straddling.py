import json, itertools, random, math
from collections import Counter

# Cargar faed y dbbi
dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
faed = json.load(open('puzzles/gsmg_5btc/bloques_salphaseion.json'))['faed']

def tokenize(s, prefixes):
    tokens = []
    i = 0
    while i < len(s):
        if s[i] in prefixes:
            if i + 1 < len(s):
                tokens.append(s[i:i+2])
                i += 2
            else:
                tokens.append(s[i])
                i += 1
        else:
            tokens.append(s[i])
            i += 1
    return tokens

# Bigramas de referencia en ingles (log-probabilities)
# Frecuencias estandar de bigramas en ingles
english_bigrams = {
    "th": 3.56, "he": 3.07, "in": 2.43, "er": 2.05, "an": 1.99, "re": 1.85, "on": 1.76,
    "at": 1.49, "en": 1.45, "nd": 1.35, "ti": 1.34, "es": 1.34, "or": 1.28, "te": 1.20,
    "of": 1.17, "ed": 1.17, "is": 1.13, "it": 1.12, "al": 1.09, "ar": 1.07, "st": 1.05,
    "to": 1.04, "nt": 1.04, "ng": 0.95, "se": 0.93, "ha": 0.93, "as": 0.87, "ou": 0.87,
    "io": 0.83, "le": 0.83, "ve": 0.83, "co": 0.79, "me": 0.79, "de": 0.76, "hi": 0.76,
    "ri": 0.73, "ro": 0.73, "ic": 0.70, "ne": 0.69, "ea": 0.69, "ra": 0.69, "ce": 0.65,
}

# Monogramas mas frecuentes
english_freq_order = "etaoinshrdlcumwfgypbvkjxqz"

def score_text(text):
    score = 0.0
    for i in range(len(text) - 1):
        bg = text[i:i+2].lower()
        if bg in english_bigrams:
            score += english_bigrams[bg]
    return score

# Candidatos de prefijos mas prometedores:
cand_prefixes = [
    {'b', 'd'}, # bd
    {'a', 'd'}, # ad (1 and 4)
    {'b', 'c'}, # bc
    {'c', 'd'}, # cd
    {'b', 'f'}, # bf
    {'b', 'h'}, # bh
    {'d', 'f'}, # df
    {'a', 'b'}, # ab
]

print("Iniciando Hill-Climbing Solver sobre FAED (484 tokens)...")

for pref in cand_prefixes:
    toks = tokenize(faed, pref)
    uniq = sorted(list(set(toks)))
    n_uniq = len(uniq)
    if n_uniq > 26:
        continue
    
    # Asignar mapeo inicial por frecuencia
    tok_counts = Counter(toks)
    sorted_toks = [t for t, _ in tok_counts.most_common()]
    
    mapping = {}
    for idx, t in enumerate(sorted_toks):
        mapping[t] = english_freq_order[idx] if idx < len(english_freq_order) else '?'
    
    # Funcion para decodificar
    def decode(m):
        return "".join(m.get(t, '?') for t in toks)
    
    cur_text = decode(mapping)
    cur_score = score_text(cur_text)
    
    # 2000 iteraciones de hill climbing
    for step in range(3000):
        # Swap two letters in mapping
        t1, t2 = random.sample(sorted_toks, 2)
        mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
        new_text = decode(mapping)
        new_score = score_text(new_text)
        
        if new_score >= cur_score:
            cur_score = new_score
        else:
            # Revert swap
            mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
            
    pref_str = "".join(sorted(pref))
    best_text = decode(mapping)
    print(f"\nPrefijos: {pref_str} | Score: {cur_score:.1f}")
    print(f"Decoded (primeros 120 chars): {best_text[:120]}")
    
    # Si score es alto, verificar si hay palabras comunes
    common_words = ["the", "that", "this", "with", "have", "from", "they", "will", "would", "there", "their", "what", "about", "which", "when", "make", "time", "just", "know", "take", "people", "into", "year", "your", "good", "some", "could", "them", "other", "than", "then", "now", "look", "only", "come", "over", "think", "also", "back", "after", "use", "two", "how", "our", "work", "first", "well", "way", "even", "new", "want", "because", "any", "these", "give", "day", "most", "us"]
    found = [w for w in common_words if w in best_text]
    print(f"Palabras encontradas: {found[:10]}")

