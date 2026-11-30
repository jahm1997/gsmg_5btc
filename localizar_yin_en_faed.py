import json

d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
faed = d['faed']

markers = ('g', 'i')
tokens = []
token_positions = []
i = 0
while i < len(faed):
    ch = faed[i]
    if ch not in markers:
        tokens.append(ch)
        token_positions.append((i, i+1))
        i += 1
    else:
        tokens.append(faed[i:i+2])
        token_positions.append((i, i+2))
        i += 2

# Best mapping from task 8855
m = {'e': 'H', 'c': 'N', 'h': 'E', 'a': 'R', 'd': 'O', 'f': 'I', 'b': 'T', 'gg': 'W', 'ii': 'A', 'gf': 'S', 'ig': 'D', 'ge': 'Y', 'if': 'U', 'ga': 'X', 'gh': 'V', 'gb': 'M', 'gi': 'C', 'ih': 'P', 'id': 'G', 'ic': 'B', 'ie': 'F', 'ia': 'Z', 'gd': 'K', 'ib': 'L', 'gc': 'Q'}

# Token index 125:
print(f"Token #125: {tokens[125]} -> {m[tokens[125]]}")
print(f"Token #126: {tokens[126]} -> {m[tokens[126]]}")
print(f"Token #127: {tokens[127]} -> {m[tokens[127]]}")

print("\nTokens around index 125 (115..135):")
for idx in range(115, 135):
    tok = tokens[idx]
    mapped = m[tok]
    print(f"  Token #{idx:03d} (faed pos {token_positions[idx][0]:03d}..{token_positions[idx][1]:03d}): '{tok}' -> '{mapped}'")

