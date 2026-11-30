import json
from pathlib import Path
from collections import Counter

# Load soup data
with open('bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    soup_data = json.load(f)

faed = soup_data['faed']
assert len(faed) == 570

# Tokenize faed (escapes 'g' and 'i')
tokens = []
idx = 0
while idx < len(faed):
    c = faed[idx]
    if c in ('g', 'i') and idx + 1 < len(faed):
        tokens.append(c + faed[idx+1])
        idx += 2
    else:
        tokens.append(c)
        idx += 1

assert len(tokens) == 436

# Delimiters:
# 0..3: faed (4)
# 4..152: Sector 1 (149)
# 153..156: MATH (4: ic, e, b, gb)
# 157..301: Sector 2 (145)
# 302..305: RED (4: a, h, ig, ig)
# 306..369: Sector 3a (64)
# 370..371: NA / ce (2: c, e)
# 372..435: Sector 3b (64)

s3a = tokens[306:370]
p_ce = tokens[370:372]
s3b = tokens[372:436]

assert len(s3a) == 64
assert len(p_ce) == 2
assert len(s3b) == 64

print(f"Sector 3a (64 tokens): {' '.join(s3a)}")
print(f"Pausa central: {' '.join(p_ce)}")
print(f"Sector 3b (64 tokens): {' '.join(s3b)}")

print("\n--- Estadísticas Sector 3a ---")
c3a = Counter(s3a)
print(f"Tokens únicos en 3a: {len(c3a)}")
print(c3a)

print("\n--- Estadísticas Sector 3b ---")
c3b = Counter(s3b)
print(f"Tokens únicos en 3b: {len(c3b)}")
print(c3b)

# Raw characters corresponding to s3a and s3b
# Find character slice in faed
# Reconstruct token-to-char mapping
token_char_spans = []
c_idx = 0
for t in tokens:
    token_char_spans.append((c_idx, c_idx + len(t), t))
    c_idx += len(t)
assert c_idx == 570

span_3a = (token_char_spans[306][0], token_char_spans[369][1])
span_3b = (token_char_spans[372][0], token_char_spans[435][1])

raw_3a = faed[span_3a[0]:span_3a[1]]
raw_3b = faed[span_3b[0]:span_3b[1]]

print(f"\nRaw chars Sector 3a ({len(raw_3a)} chars): {raw_3a}")
print(f"Raw chars Sector 3b ({len(raw_3b)} chars): {raw_3b}")
