import sys
import random
import json
from pathlib import Path

BASE_DIR = Path("puzzles/gsmg_5btc")
sys.path.insert(0, str(BASE_DIR))
from test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling import score_qg, load_quadgrams

QG, QG_FLOOR = load_quadgrams()

with open(BASE_DIR / "bloques_salphaseion.json", "r") as f:
    faed = json.load(f)["faed"]

tokens = []
i = 0
while i < len(faed):
    c = faed[i]
    if c in ('g', 'i'):
        tokens.append(c + faed[i+1])
        i += 2
    else:
        tokens.append(c)
        i += 1

# Take tokens and shuffle them (Ablation null control)
random.seed(12345)
shuffled_tokens = list(tokens)
random.shuffle(shuffled_tokens)

unique_tokens = sorted(list(set(tokens)))
tok2idx = {t: i for i, t in enumerate(unique_tokens)}
shuffled_idx = [tok2idx[t] for t in shuffled_tokens]
real_idx = [tok2idx[t] for t in tokens]

# 8 SENORITA letters fixed
fixed_map = {'a': 'I', 'b': 'T', 'c': 'A', 'd': 'N', 'e': 'E', 'f': 'O', 'h': 'S', 'ih': 'R'}
fixed_indices = {tok2idx[t]: char for t, char in fixed_map.items()}

all_letters = 'ABCDEFGHIKLMNOPQRSTUVWXYZ'
used_letters = set(fixed_map.values())
free_letters = [c for c in all_letters if c not in used_letters]
free_token_indices = [i for i in range(len(unique_tokens)) if i not in fixed_indices]

def run_anneal(seq_indices, steps=2500):
    curr_perm = list(free_letters)
    random.shuffle(curr_perm)
    curr_key = {idx: char for idx, char in fixed_indices.items()}
    for idx, char in zip(free_token_indices, curr_perm):
        curr_key[idx] = char
    t = ''.join(curr_key[idx] for idx in seq_indices)
    curr_sc = score_qg(t, QG, QG_FLOOR)
    best_sc = curr_sc
    best_text = t
    temp = 0.5
    for s in range(steps):
        i1, i2 = random.sample(range(len(free_letters)), 2)
        curr_perm[i1], curr_perm[i2] = curr_perm[i2], curr_perm[i1]
        for idx, char in zip(free_token_indices, curr_perm):
            curr_key[idx] = char
        cand_t = ''.join(curr_key[idx] for idx in seq_indices)
        cand_sc = score_qg(cand_t, QG, QG_FLOOR)
        if cand_sc > curr_sc:
            curr_sc = cand_sc
            if cand_sc > best_sc:
                best_sc = cand_sc
                best_text = cand_t
        else:
            curr_perm[i1], curr_perm[i2] = curr_perm[i2], curr_perm[i1]
        temp *= 0.998
    return best_sc, best_text

print("Running MCMC on REAL faed tokens...")
s_real, t_real = run_anneal(real_idx)
print(f"Real tokens best score: {s_real:.3f}")
print("Real sample:", t_real[:60])

print("\nRunning MCMC on SHUFFLED (Random Noise) tokens...")
s_shuf, t_shuf = run_anneal(shuffled_idx)
print(f"Shuffled tokens best score: {s_shuf:.3f}")
print("Shuffled sample:", t_shuf[:60])
