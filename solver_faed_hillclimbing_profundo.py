import json
import random
import math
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

unique_tokens = sorted(list(set(tokens)))
assert len(unique_tokens) == 25

ALPHABET = list("ABCDEFGHIKLMNOPQRSTUVWXYZ") # 25 letters

# English bigram & trigram frequencies (log-probabilities scaled)
# Standard English frequencies
ENG_UNIGRAMS = {
    'E': 12.02, 'T': 9.10, 'A': 8.12, 'O': 7.68, 'I': 7.31, 'N': 6.95,
    'S': 6.28, 'R': 6.02, 'H': 5.92, 'D': 4.32, 'L': 3.98, 'U': 2.88,
    'C': 2.71, 'M': 2.61, 'F': 2.30, 'Y': 2.11, 'W': 2.09, 'G': 2.03,
    'P': 1.82, 'B': 1.49, 'V': 1.11, 'K': 0.69, 'X': 0.17, 'Q': 0.11, 'Z': 0.07
}

COMMON_TRIGRAMS = {
    "THE": 35, "AND": 25, "ING": 22, "ENT": 18, "ION": 17, "HER": 16, "FOR": 15,
    "THA": 14, "NTH": 14, "INT": 13, "ERE": 13, "TIO": 12, "TER": 12, "EST": 11,
    "ERS": 11, "ATI": 11, "HAT": 11, "ATE": 10, "ALL": 10, "ETH": 10, "HES": 9,
    "VER": 9, "HIS": 9, "OFT": 8, "ITH": 8, "FTH": 8, "STH": 8, "OTH": 8,
    "RES": 8, "ONT": 8, "WIT": 8, "THI": 8, "WAS": 7, "YOU": 15, "NOT": 12,
    "BUT": 10, "ARE": 10, "OUT": 9, "REVE": 15, "EVER": 12, "ERSE": 14, "VERS": 14,
    "BITH": 15, "HERE": 15, "YIN": 18, "YAN": 18, "ANG": 18, "PRIM": 15, "RABB": 15
}

COMMON_BIGRAMS = {
    "TH": 16, "HE": 14, "IN": 12, "ER": 12, "AN": 11, "RE": 10, "ED": 9, "ON": 9,
    "ES": 9, "ST": 8, "EN": 8, "AT": 8, "TO": 8, "NT": 7, "HA": 7, "ND": 7,
    "OU": 7, "EA": 7, "NG": 7, "AS": 7, "OR": 7, "TI": 7, "IS": 6, "ET": 6,
    "IT": 6, "AR": 6, "TE": 6, "SE": 6, "HI": 6, "OF": 6
}

# 100 top English words
WORDS = [
    "THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT",
    "FROM", "THEY", "SAY", "HER", "SHE", "WILL", "ONE", "ALL", "WOULD", "THERE",
    "THEIR", "WHAT", "OUT", "ABOUT", "WHO", "GET", "WHICH", "WHEN", "MAKE", "CAN",
    "LIKE", "TIME", "JUST", "KNOW", "TAKE", "INTO", "YEAR", "YOUR", "GOOD", "SOME",
    "COULD", "THEM", "SEE", "OTHER", "THAN", "THEN", "LOOK", "ONLY", "COME", "ITS",
    "OVER", "THINK", "ALSO", "BACK", "AFTER", "USE", "TWO", "HOW", "OUR", "WORK",
    "FIRST", "WELL", "WAY", "EVEN", "NEW", "WANT", "BECAUSE", "ANY", "THESE", "GIVE",
    "MOST", "YIN", "YANG", "YINYANG", "SALVATION", "RABBIT", "MATRIX", "COSMIC",
    "DUALITY", "PRIME", "SECRET", "PRIVATE", "KEY", "BITCOIN", "CHOICE", "FREE",
    "REVERSE", "BIT", "HERE", "LAST", "COMMAND", "HINT"
]

def score(text):
    s = 0
    # Bigrams
    for i in range(len(text) - 1):
        bg = text[i:i+2]
        if bg in COMMON_BIGRAMS:
            s += COMMON_BIGRAMS[bg]
    # Trigrams
    for i in range(len(text) - 2):
        tg = text[i:i+3]
        if tg in COMMON_TRIGRAMS:
            s += COMMON_TRIGRAMS[tg] * 2
    # Words
    for w in WORDS:
        c = text.count(w)
        if c > 0:
            s += c * len(w) * 15
    return s

def run_deep_solver(restarts=50, steps=4000):
    best_score = -1
    best_map = None
    best_text = ""
    
    # Sort tokens by frequency for smart init
    c_tok = Counter(tokens)
    freq_tokens = [tok for tok, _ in c_tok.most_common()]
    # Frequency alphabet
    freq_alpha = list("ETAOINSHRDLCUMWFGYPBVKXQZ")
    
    print(f"Iniciando Optimizador Profundo: {restarts} reinicios x {steps} pasos...")
    t0 = time.time()
    
    for r in range(restarts):
        # Biased shuffle
        current_alpha = list(freq_alpha)
        # Small shuffle
        for _ in range(5):
            i1, i2 = random.randint(0, 24), random.randint(0, 24)
            current_alpha[i1], current_alpha[i2] = current_alpha[i2], current_alpha[i1]
            
        mapping = {tok: current_alpha[i] for i, tok in enumerate(freq_tokens)}
        current_text = "".join([mapping[t] for t in tokens])
        current_score = score(current_text)
        
        # Annealing / Hill-climbing
        temp = 10.0
        cooling = 0.999
        
        for step in range(steps):
            t1, t2 = random.sample(unique_tokens, 2)
            mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
            
            cand_text = "".join([mapping[t] for t in tokens])
            cand_score = score(cand_text)
            
            delta = cand_score - current_score
            if delta > 0:
                current_score = cand_score
                current_text = cand_text
            elif temp > 0.1 and math.exp(delta / temp) > random.random():
                current_score = cand_score
                current_text = cand_text
            else:
                # revert
                mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
                
            temp *= cooling
            
        if current_score > best_score:
            best_score = current_score
            best_map = dict(mapping)
            best_text = current_text
            print(f"[{r+1:02d}/{restarts}] Nuevo RÉCORD! Score={best_score}")
            print(f"  Inicio: {best_text[:65]}...")
            print(f"  Final:  ...{best_text[-65:]}\n")
            
    t1 = time.time()
    print("=" * 75)
    print(f"OPTIMIZACIÓN COMPLETADA en {t1-t0:.2f}s | Mejor Score: {best_score}")
    print("TEXTO COMPLETO (436 caracteres):")
    print(best_text)
    print("\nMAPEO DE TOKENS DEL TABLERO:")
    print(best_map)
    
    # Save best text to file
    with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/faed_vic_descifrado_candidato.txt', 'w') as f:
        f.write(best_text + "\n\nMAPPING:\n" + str(best_map))

run_deep_solver(restarts=60, steps=5000)

