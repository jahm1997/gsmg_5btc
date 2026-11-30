import json
from collections import Counter
import random
import math
import time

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

ALPHABET = "ABCDEFGHIKLMNOPQRSTUVWXYZ" # 25 letters

COMMON_WORDS = [
    "THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT",
    "FROM", "THEY", "SAY", "HER", "SHE", "WILL", "ONE", "ALL", "WOULD", "THERE",
    "THEIR", "WHAT", "OUT", "ABOUT", "WHO", "GET", "WHICH", "WHEN", "MAKE", "CAN",
    "LIKE", "TIME", "JUST", "KNOW", "TAKE", "INTO", "YEAR", "YOUR", "GOOD", "SOME",
    "COULD", "THEM", "SEE", "OTHER", "THAN", "THEN", "LOOK", "ONLY", "COME", "ITS",
    "OVER", "THINK", "ALSO", "BACK", "AFTER", "USE", "TWO", "HOW", "OUR", "WORK",
    "FIRST", "WELL", "WAY", "EVEN", "NEW", "WANT", "BECAUSE", "ANY", "THESE", "GIVE",
    "MOST", "YIN", "YANG", "YINYANG", "SALVATION", "RABBIT", "MATRIX", "COSMIC",
    "DUALITY", "PRIME", "SECRET", "PRIVATE", "KEY", "BITCOIN", "CHOICE", "FREE"
]

COMMON_TRIGRAMS = {
    "THE": 30, "AND": 20, "ING": 18, "ENT": 15, "ION": 14, "HER": 13, "FOR": 12,
    "THA": 11, "NTH": 11, "INT": 10, "ERE": 10, "TIO": 9, "TER": 9, "EST": 8,
    "ERS": 8, "ATI": 8, "HAT": 8, "ATE": 7, "ALL": 7, "ETH": 7, "HES": 6, "VER": 6,
    "HIS": 6, "OFT": 5, "ITH": 5, "FTH": 5, "STH": 5, "OTH": 5, "RES": 5, "ONT": 5
}

COMMON_BIGRAMS = {
    "TH": 15, "HE": 13, "IN": 11, "ER": 11, "AN": 10, "RE": 9, "ED": 8, "ON": 8,
    "ES": 8, "ST": 7, "EN": 7, "AT": 7, "TO": 7, "NT": 6, "HA": 6, "ND": 6,
    "OU": 6, "EA": 6, "NG": 6, "AS": 6, "OR": 6, "TI": 6, "IS": 5, "ET": 5,
    "IT": 5, "AR": 5, "TE": 5, "SE": 5, "HI": 5, "OF": 5
}

def score_text(text):
    score = 0
    # Bigram score
    for i in range(len(text) - 1):
        bg = text[i:i+2]
        if bg in COMMON_BIGRAMS:
            score += COMMON_BIGRAMS[bg]
    # Trigram score
    for i in range(len(text) - 2):
        tg = text[i:i+3]
        if tg in COMMON_TRIGRAMS:
            score += COMMON_TRIGRAMS[tg] * 2
    # Word score
    for w in COMMON_WORDS:
        cnt = text.count(w)
        if cnt > 0:
            score += cnt * len(w) * 10
    return score

def solve_hill_climbing(restarts=15, steps_per_restart=2000):
    best_overall_score = -1
    best_overall_mapping = None
    best_overall_text = ""
    
    print(f"Iniciando Hill-Climbing ({restarts} reinicios, {steps_per_restart} pasos cada uno)...")
    t0 = time.time()
    
    for r in range(restarts):
        # Initial random or frequency-biased permutation
        alpha_list = list(ALPHABET)
        random.shuffle(alpha_list)
        mapping = {tok: alpha_list[idx] for idx, tok in enumerate(unique_tokens)}
        
        current_text = "".join([mapping[t] for t in tokens])
        current_score = score_text(current_text)
        
        for step in range(steps_per_restart):
            # Pick 2 tokens to swap
            t1, t2 = random.sample(unique_tokens, 2)
            mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
            
            new_text = "".join([mapping[t] for t in tokens])
            new_score = score_text(new_text)
            
            if new_score > current_score:
                current_score = new_score
                current_text = new_text
            else:
                # revert
                mapping[t1], mapping[t2] = mapping[t2], mapping[t1]
                
        if current_score > best_overall_score:
            best_overall_score = current_score
            best_overall_mapping = dict(mapping)
            best_overall_text = current_text
            print(f"[{r+1:02d}/{restarts}] Nuevo récord score={current_score}!")
            print(f"  Muestra: {current_text[:90]}...\n")
            
    t1 = time.time()
    print(f"Búsqueda finalizada en {t1-t0:.2f}s. Mejor score: {best_overall_score}")
    print(f"\nTexto descifrado completo (436 caracteres):\n{best_overall_text}")
    
    # Check if 'YIN' or 'YANG' or 'SALVATION' in text:
    for word in ["YIN", "YANG", "YINYANG", "SALVATION", "RABBIT", "SECRET"]:
        if word in best_overall_text:
            print(f"\n🔥 ENCONTRADA PALABRA CLAVE: '{word}' en posición {best_overall_text.find(word)}!")

solve_hill_climbing(restarts=20, steps_per_restart=2500)

