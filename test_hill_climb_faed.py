import json
import math
import random
import time
from collections import Counter

# 1. Load quadgrams
print("Loading quadgrams...")
quadgrams = {}
with open("puzzles/gsmg_5btc/quadgrams_generated.tsv", "r") as f:
    for line in f:
        parts = line.strip().split("\t")
        if len(parts) == 2:
            quadgrams[parts[0]] = float(parts[1])

floor_score = -10.0

def score_text(text):
    s = 0.0
    for i in range(len(text) - 3):
        q = text[i:i+4]
        s += quadgrams.get(q, floor_score)
    return s

# 2. Load faed tokens
with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    soup = json.load(f)
faed = soup["faed"]

tokens = []
idx = 0
while idx < len(faed):
    c = faed[idx]
    if c in ("g", "i"):
        tokens.append(c + faed[idx+1])
        idx += 2
    else:
        tokens.append(c)
        idx += 1

unique_tokens = sorted(list(set(tokens)))
assert len(unique_tokens) == 25

# Letter pool of 25 letters (omitting J or Q or Z)
alphabet_25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ" # J omitted

# Frequency heuristic initialization
# English frequencies:
freq_eng = "ETAOINSHRDLCUMWFGYPBVKXQZ"
c_tok = Counter(tokens)
sorted_toks = [tok for tok, _ in c_tok.most_common()]

init_map = {tok: freq_eng[i] for i, tok in enumerate(sorted_toks)}

# Hill climbing function
def hill_climb(num_restarts=5, steps_per_restart=3000):
    best_overall_score = -float("inf")
    best_overall_text = ""
    best_overall_map = None
    
    for restart in range(num_restarts):
        # Start from freq heuristic or random permutation of alphabet
        letters = list(alphabet_25)
        if restart == 0:
            cur_map = dict(init_map)
        else:
            random.shuffle(letters)
            cur_map = {tok: letters[i] for i, tok in enumerate(unique_tokens)}
        
        cur_text = "".join(cur_map[t] for t in tokens)
        cur_score = score_text(cur_text)
        
        for step in range(steps_per_restart):
            # Pick two random tokens and swap their letters
            t1, t2 = random.sample(unique_tokens, 2)
            new_map = dict(cur_map)
            new_map[t1], new_map[t2] = new_map[t2], new_map[t1]
            
            new_text = "".join(new_map[t] for t in tokens)
            new_score = score_text(new_text)
            
            if new_score > cur_score:
                cur_score = new_score
                cur_map = new_map
                cur_text = new_text
        
        print(f"Restart {restart+1}/{num_restarts}: Score = {cur_score:.2f}")
        print(f"  Snippet: {cur_text[:100]}")
        
        if cur_score > best_overall_score:
            best_overall_score = cur_score
            best_overall_text = cur_text
            best_overall_map = cur_map
            
    return best_overall_score, best_overall_text, best_overall_map

print("\nRunning hill climbing on faed tokens...")
t0 = time.time()
best_s, best_t, best_m = hill_climb(num_restarts=5, steps_per_restart=4000)
print(f"\nDone in {time.time()-t0:.2f} s")
print(f"Best score: {best_s:.2f}")
print("Decoded text:")
print(best_t)
