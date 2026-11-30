import json

with open('puzzles/gsmg_5btc/bloques_salphaseion.json', 'r') as f:
    data = json.load(f)

dbbi = data['dbbi']
faed = data['faed']

parts = dbbi.split('b')
# Part mapping: letter -> string
table = {}
for i, p in enumerate(parts):
    if p: # non-empty
        table[chr(ord('a') + i)] = p

print("Table entries:", len(table))
for k, v in sorted(table.items()):
    print(f"{k} -> {v}")

# Invert table: string -> list of letters
inv_table = {}
for k, v in table.items():
    inv_table.setdefault(v, []).append(k)

print("\nInverse table unique patterns:", len(inv_table))
for k, v in sorted(inv_table.items(), key=lambda x: -len(x[0])):
    print(f"{k} -> {v}")

# Check if faed can be parsed using these patterns
# Dynamic programming / memoized search to find parses of faed (or prefixes of faed)
memo = {}
def parse(idx):
    if idx == len(faed):
        return [[]]
    if idx in memo:
        return memo[idx]
    
    res = []
    # try all patterns
    for pat, letters in inv_table.items():
        if faed.startswith(pat, idx):
            sub = parse(idx + len(pat))
            for s in sub[:5]: # take up to 5 branches
                for l in letters:
                    res.append([l] + s)
                    if len(res) >= 10:
                        break
        if len(res) >= 10:
            break
    memo[idx] = res
    return res

print("\nAttempting to parse faed using the dbbi patterns...")
parses = parse(0)
print(f"Total parses found from index 0: {len(parses)}")
if parses:
    for p in parses[:3]:
        print("Parse:", ''.join(p))
else:
    # Find how far we can get
    max_idx = 0
    for idx in range(len(faed)):
        if idx in memo and memo[idx]:
            max_idx = idx
    print(f"Max prefix matched: {max_idx} / {len(faed)}")
    print(f"Remaining unmatched text starts with: {faed[max_idx:max_idx+30]!r}")

