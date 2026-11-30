import json
import itertools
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

# Row 0 tokens (7): a, b, c, d, e, f, h
row0_tokens = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
# Row 1 tokens (9): ga, gb, gc, gd, ge, gf, gg, gh, gi
row1_tokens = ['ga', 'gb', 'gc', 'gd', 'ge', 'gf', 'gg', 'gh', 'gi']
# Row 2 tokens (9): ia, ib, ic, id, ie, if, ig, ih, ii
row2_tokens = ['ia', 'ib', 'ic', 'id', 'ie', 'if', 'ig', 'ih', 'ii']

ALPHABET_25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ" # 25 letters (no J)

# Candidate 7-letter mnemonics for Row 0:
candidate_mnemonics = [
    "ETAOINS", "ESTONIA", "SENORIT", "SALVATI", "GENESIS", "RABBITS",
    "THEORIG", "MATRIXS", "ORACLES", "FUBCDOR", "YINYANG", "COSMICD",
    "BTCGSMG", "DUALITY", "ARCHICO", "CHOICES", "FREEDOM"
]

print("Probando tableros VIC estándar basados en mnemónicos de Fila 0...")

def build_board(row0_word):
    # deduplicate row0_word
    seen = set()
    r0 = []
    for c in row0_word.upper().replace('J', 'I'):
        if c not in seen and c in ALPHABET_25:
            seen.add(c)
            r0.append(c)
    # pad or truncate r0 to 7
    for c in "ETAOINSHRDLU":
        if len(r0) >= 7: break
        if c not in seen and c in ALPHABET_25:
            seen.add(c)
            r0.append(c)
            
    # Remaining 18 letters
    remaining = [c for c in ALPHABET_25 if c not in seen]
    assert len(remaining) == 18, f"Error: len remaining is {len(remaining)}"
    
    r1 = remaining[:9]
    r2 = remaining[9:]
    
    # Map to tokens
    board = {}
    for tok, letter in zip(row0_tokens, r0):
        board[tok] = letter
    for tok, letter in zip(row1_tokens, r1):
        board[tok] = letter
    for tok, letter in zip(row2_tokens, r2):
        board[tok] = letter
    return board

for mnem in candidate_mnemonics:
    board = build_board(mnem)
    pt = "".join([board[t] for t in tokens])
    
    # Check for English words
    words_found = []
    for w in ["THE", "AND", "YOU", "FOR", "THAT", "RABBIT", "MATRIX", "BIT", "HERE", "YIN", "YANG"]:
        if w in pt:
            words_found.append(w)
            
    if len(words_found) >= 2 or "THE" in pt:
        print(f"\nMnemónico '{mnem}': Palabras={words_found}")
        print(f"  Primeros 100 chars: {pt[:100]}")
        print(f"  Últimos 60 chars:   {pt[-60:]}")

