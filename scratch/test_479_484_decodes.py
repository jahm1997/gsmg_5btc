import json
from collections import Counter

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi'] # 91 chars
faed = bloques['faed'] # 570 chars
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# Options for col0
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

toks_479, rem_479 = tokenize_vic(s_479, 'g', 'i')
toks_484, rem_484 = tokenize_vic(s_484, 'g', 'i')

print(f"s_479 tokens: len={len(toks_479)}, rem={rem_479}")
print(f"s_484 tokens: len={len(toks_484)}, rem={rem_484}")

c_479 = Counter(toks_479)
c_484 = Counter(toks_484)

print("\n--- Unique tokens in 479:", len(c_479))
print("Top 10 tokens in 479:", c_479.most_common(10))

print("\n--- Unique tokens in 484:", len(c_484))
print("Top 10 tokens in 484:", c_484.most_common(10))

# Index of Coincidence
def calc_ic(counter, total_len):
    return sum(v * (v - 1) for v in counter.values()) / (total_len * (total_len - 1))

print(f"\nIC 479: {calc_ic(c_479, len(toks_479)):.5f}")
print(f"IC 484: {calc_ic(c_484, len(toks_484)):.5f}")
