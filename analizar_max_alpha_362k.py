import itertools
import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r") as f:
    dbbi = json.load(f)["dbbi"]

letters = "abcdefghi"
L = len(dbbi)
W = {c: 0 for c in letters}
for k, c in enumerate(dbbi):
    W[c] += 9 ** (L - 1 - k)
weights = [W[c] for c in letters]

max_alpha = 0
best_samples = []

for idx, perm in enumerate(itertools.permutations(range(9))):
    N = sum(d * w for d, w in zip(perm, weights))
    if N == 0: continue
    byte_len = (N.bit_length() + 7) // 8
    b_raw = N.to_bytes(byte_len, "big")
    alpha = sum(1 for b in b_raw if (97 <= b <= 122) or (65 <= b <= 90) or (48 <= b <= 57) or b == 32)
    if alpha > max_alpha:
        max_alpha = alpha
        best_samples.append((alpha, byte_len, perm, b_raw))

print(f"Máximo alpha encontrado en las 362,880 permutaciones: {max_alpha}")
for a, bl, p, b in best_samples[-5:]:
    txt = "".join(chr(x) if 32 <= x <= 126 else "." for x in b)
    print(f"Alpha: {a}/{bl} | Perm: {p} | Text: '{txt}'")

