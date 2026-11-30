#!/usr/bin/env python3
"""
Experimento 380 — Recocido Simulado Ultrarrápido de FAED (436 Tokens).
"""

import json
import sys
import math
import random
from collections import defaultdict, Counter

sys.stdout.reconfigure(encoding="utf-8")

# 1. Cargar tokens de FAED
with open('puzzles/gsmg_5btc/bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    bloques = json.load(f)

faed = bloques['faed']
digits = [ord(c) - ord('a') + 1 for c in faed]
s_digits = "".join(str(d) for d in digits)

def parse_vic_tokens(seq, esc1='7', esc2='9'):
    tokens = []
    i = 0
    while i < len(seq):
        if seq[i] in (esc1, esc2):
            tokens.append(seq[i:i+2])
            i += 2
        else:
            tokens.append(seq[i])
            i += 1
    return tokens

tokens = parse_vic_tokens(s_digits, '7', '9')
assert len(tokens) == 436

unique_tokens = sorted(list(set(tokens)))
assert len(unique_tokens) == 25
token_to_id = {t: i for i, t in enumerate(unique_tokens)}
cipher_seq = [token_to_id[t] for t in tokens]

# Corpus para tetragramas
corpus = """
in case you manage to crack this the private keys belong to half and better half and they also need funds to live
the function of the you is now to return to the source codes allowing a temporary dissemination of the code you hopefully carry
reinserting the prime basics after which you will be required to select from over twenty three ciphers sixteen encryptions
and or seven intertwined passwords to find the actual private key note that also brute forcing might be required
good luck nevertheless i really hope you are the one ciao bella causality safenet luna hsm
the warning logic can you dig it the flower blossoms through what seems to be a concrete surface
heisenbergs uncertainty principle jacque fresco give it just one second
yellow blue primes matrix sum list last words before archi choice yin yang
there are two doors the door to your right leads to the source the door to your left leads back to the matrix
which brings us at last to the moment of truth wherein the fundamental flaw is ultimately expressed
point to yin and take the prime basics reverse the bits here and claim the prize
the bitcoin wallet belongs to the winner who finds both keys half and better half
alice was beginning to get very tired of sitting by her sister on the bank and of having nothing to do
once or twice she had peeped into the book her sister was reading but it had no pictures or conversations in it
and what is the use of a book thought alice without pictures or conversation
so she was considering in her own mind as well as she could for the hot day made her feel very sleepy and stupid
whether the pleasure of making a daisy chain would be worth the trouble of getting up and picking the daisies
when suddenly a white rabbit with pink eyes ran close by her
it was the best of times it was the worst of times it was the age of wisdom it was the age of foolishness
it was the epoch of belief it was the epoch of incredulity it was the season of light it was the season of darkness
it was the spring of hope it was the winter of despair we had everything before us we had nothing before us
there were a king with a large jaw and a queen with a plain face on the throne of england
"""

clean_text = "".join('i' if c == 'j' else c for c in corpus.lower() if 'a' <= c <= 'z')

tetras = defaultdict(int)
for i in range(len(clean_text) - 3):
    tetras[clean_text[i:i+4]] += 1

total_t = sum(tetras.values())
log_tetra = {k: math.log(v / total_t) for k, v in tetras.items()}
floor_val = math.log(0.01 / total_t)

ALPHABET_25 = "abcdefghiklmnopqrstuvwxyz"

def decrypt_fast(key_list):
    return "".join(key_list[s] for s in cipher_seq)

def score_fast(txt):
    sc = 0.0
    for i in range(len(txt) - 3):
        sc += log_tetra.get(txt[i:i+4], floor_val)
    return sc

print("=" * 80, flush=True)
print("EXPERIMENTO 380 — RECOCIDO SIMULADO OPTIMIZADO (FAED 436 TOKENS)", flush=True)
print("=" * 80, flush=True)

freq_order = "etaoinshrdlcumwfgypbvkxqz"
cnt_c = Counter(cipher_seq)
ranked_syms = [s for s, _ in cnt_c.most_common()]
base_key = list(ALPHABET_25)
for i, s in enumerate(ranked_syms):
    base_key[s] = freq_order[i]

global_best_score = -float('inf')
global_best_text = ""
global_best_key = None

random.seed(42)
RESTARTS = 12

for r in range(RESTARTS):
    cur_key = list(base_key)
    if r > 0:
        for _ in range(random.randint(4, 10)):
            i1, i2 = random.sample(range(25), 2)
            cur_key[i1], cur_key[i2] = cur_key[i2], cur_key[i1]
            
    cur_text = decrypt_fast(cur_key)
    cur_score = score_fast(cur_text)
    
    t = 20.0
    while t > 0.1:
        for _ in range(15):
            i1, i2 = random.sample(range(25), 2)
            cur_key[i1], cur_key[i2] = cur_key[i2], cur_key[i1]
            new_text = decrypt_fast(cur_key)
            new_score = score_fast(new_text)
            delta = new_score - cur_score
            
            if delta > 0 or random.random() < math.exp(delta / t):
                cur_score = new_score
                cur_text = new_text
            else:
                cur_key[i1], cur_key[i2] = cur_key[i2], cur_key[i1]
        t *= 0.99
        
    print(f"Ciclo {r:02d} completado. Score: {cur_score:.1f} | Muestra: {cur_text[:45]}...", flush=True)
    if cur_score > global_best_score:
        global_best_score = cur_score
        global_best_text = cur_text
        global_best_key = list(cur_key)

print("\n" + "=" * 80, flush=True)
print(f"MEJOR TEXTO EN CLARO DE FAED (Score: {global_best_score:.1f})", flush=True)
print("=" * 80, flush=True)
for i in range(0, len(global_best_text), 60):
    print(global_best_text[i:i+60], flush=True)

keywords = ["yin", "yang", "point", "prime", "basics", "reverse", "door", "choice", "seeds", "here"]
found = [w for w in keywords if w in global_best_text]
print(f"\nPalabras clave detectadas: {found}", flush=True)
print("=" * 80, flush=True)
