import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r") as f:
    data = json.load(f)

faed = data["faed"]

tokens = []
idx = 0
n = len(faed)
while idx < n:
    ch = faed[idx]
    if ch in ('g', 'i'):
        tokens.append(ch + faed[idx + 1])
        idx += 2
    else:
        tokens.append(ch)
        idx += 1

print(f"Total tokens: {len(tokens)}")

# Print tokens in lines of 20
for line_idx in range(0, len(tokens), 20):
    line_tokens = tokens[line_idx : line_idx + 20]
    print(f"T{line_idx:03d}-{line_idx+len(line_tokens)-1:03d}: " + " ".join(f"{t:2s}" for t in line_tokens))
