import json
from collections import Counter

with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r") as f:
    data = json.load(f)

faed = data["faed"]
print(f"Len faed: {len(faed)}")

# Tokenize using g and i as escapes
# If a character is 'g' or 'i', it takes the next character as part of a 2-char token.
# Otherwise, it's a 1-char token.

tokens = []
idx = 0
n = len(faed)
while idx < n:
    ch = faed[idx]
    if ch in ('g', 'i'):
        if idx + 1 < n:
            token = ch + faed[idx + 1]
            tokens.append(token)
            idx += 2
        else:
            tokens.append(ch)
            idx += 1
    else:
        tokens.append(ch)
        idx += 1

print(f"Total tokens: {len(tokens)}")
print(f"Unique tokens: {len(set(tokens))}")
token_counts = Counter(tokens)
print("\nTokens sorted by frequency:")
for tok, cnt in token_counts.most_common():
    print(f"  {tok:3s}: {cnt:3d} ({cnt/len(tokens)*100:5.2f}%)")

# Partition into the 3 tiers:
# Tier 0: 1-char tokens (not starting with g or i)
tier0 = sorted([tok for tok in token_counts if len(tok) == 1])
# Tier 1: 2-char tokens starting with g
tier1 = sorted([tok for tok in token_counts if tok.startswith('g')])
# Tier 2: 2-char tokens starting with i
tier2 = sorted([tok for tok in token_counts if tok.startswith('i')])

print(f"\nTier 0 (len {len(tier0)}): {tier0}")
print(f"Tier 1 (g-escape, len {len(tier1)}): {tier1}")
print(f"Tier 2 (i-escape, len {len(tier2)}): {tier2}")
print(f"Total categories: {len(tier0)} + {len(tier1)} + {len(tier2)} = {len(tier0) + len(tier1) + len(tier2)}")
