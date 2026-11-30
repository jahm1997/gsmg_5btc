import json
from collections import Counter

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi']
faed = bloques['faed']
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

opciones = []
for i in range(91):
    d = ord(dbbi[i]) - ord('a')
    m = ord(M91[i].lower()) - ord('a')
    opts = sorted(list({chr(ord('a') + (d + 9*k - m) % 26) for k in (0, 1, 2)}))
    opciones.append(opts)
col0 = "".join(o[0] for o in opciones)

faed_nums = [ord(c) - ord('a') for c in faed]
dbbi_nums = [ord(c) - ord('a') for c in dbbi]
col0_nums = [ord(c) - ord('a') for c in col0]

s_479 = "".join(chr(ord('a') + (faed_nums[i] + dbbi_nums[i % 91]) % 9) for i in range(570))
s_484 = "".join(chr(ord('a') + (faed_nums[i] + col0_nums[i % 91]) % 9) for i in range(570))

def tokenize_vic(s, esc1='g', esc2='i'):
    toks = []
    i = 0
    while i < len(s):
        if s[i] in (esc1, esc2):
            if i + 1 < len(s):
                toks.append(s[i:i+2])
                i += 2
            else:
                return toks, 1
        else:
            toks.append(s[i])
            i += 1
    return toks, 0

toks_479, _ = tokenize_vic(s_479, 'g', 'i')
toks_484, _ = tokenize_vic(s_484, 'g', 'i')

# The 25 tokens in order:
# Single tokens: a, b, c, d, e, f, h (ordered)
# Esc1 tokens: ga, gb, gc, gd, ge, gf, gg, gh, gi
# Esc2 tokens: ia, ib, ic, id, ie, if, ig, ih, ii
token_list = ['a', 'b', 'c', 'd', 'e', 'f', 'h'] + \
             ['g'+c for c in 'abcdefghi'] + \
             ['i'+c for c in 'abcdefghi']

print(f"Total tokens defined: {len(token_list)}")

# Test mapping 1: standard 25-letter alphabet A-Z (no J)
alpha_25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
map_std = {token_list[i]: alpha_25[i] for i in range(25)}

# Test mapping 2: Phase 3.2 VIC key FUBCDORA LETHINGKY MVPS JQZXW (25 letters, omitting dot)
vic_key_25 = "FUBCDORALETHINGKYMVPSJQZX" # 25 letters
map_vic = {token_list[i]: vic_key_25[i] for i in range(25)}

dec_std_479 = "".join(map_std.get(t, '?') for t in toks_479)
dec_vic_479 = "".join(map_vic.get(t, '?') for t in toks_479)

print("\n--- s_479 with Standard Alpha (first 100) ---")
print(dec_std_479[:100])

print("\n--- s_479 with VIC Key (first 100) ---")
print(dec_vic_479[:100])

dec_std_484 = "".join(map_std.get(t, '?') for t in toks_484)
dec_vic_484 = "".join(map_vic.get(t, '?') for t in toks_484)

print("\n--- s_484 with Standard Alpha (first 100) ---")
print(dec_std_484[:100])

print("\n--- s_484 with VIC Key (first 100) ---")
print(dec_vic_484[:100])
