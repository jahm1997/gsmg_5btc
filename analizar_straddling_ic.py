import json, itertools
from collections import Counter

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
faed = json.load(open('puzzles/gsmg_5btc/bloques_salphaseion.json'))['faed']

def tokenize(s, prefixes):
    tokens = []
    i = 0
    while i < len(s):
        if s[i] in prefixes:
            if i + 1 < len(s):
                tokens.append(s[i:i+2])
                i += 2
            else:
                tokens.append(s[i])
                i += 1
        else:
            tokens.append(s[i])
            i += 1
    return tokens

def calc_ic(tokens):
    N = len(tokens)
    if N <= 1: return 0.0
    counts = Counter(tokens)
    return sum(f * (f - 1) for f in counts.values()) / (N * (N - 1))

symbols = "abcdefghi" # 1..9

results = []

# Probar 2 prefijos (36 combinaciones) y 3 prefijos (84 combinaciones)
for k in [2, 3]:
    for pref_tuple in itertools.combinations(symbols, k):
        prefixes = set(pref_tuple)
        
        # Test on faed (570 chars)
        toks_faed = tokenize(faed, prefixes)
        ic_faed = calc_ic(toks_faed)
        
        # Test on dbbi (91 chars)
        toks_dbbi = tokenize(dbbi, prefixes)
        ic_dbbi = calc_ic(toks_dbbi)
        
        results.append((ic_faed, ic_dbbi, prefixes, len(toks_faed), len(toks_dbbi), len(set(toks_faed)), len(set(toks_dbbi))))

# Ordenar por IC de faed descendente
results.sort(key=lambda x: x[0], reverse=True)

print(f"Top 15 particiones por Índice de Coincidencia (IC) en FAED (English ~ 0.067, Random ~ 0.038):\n")
print(f"{'Rank':<5} | {'Prefijos':<12} | {'IC Faed':<8} | {'Tokens Faed':<11} | {'Uniq Faed':<10} | {'IC Dbbi':<8} | {'Tokens Dbbi':<11} | {'Uniq Dbbi'}")
print("-" * 85)

for rank, (ic_f, ic_d, pref, n_f, n_d, u_f, u_d) in enumerate(results[:15], 1):
    pref_str = "".join(sorted(pref))
    print(f"{rank:<5} | {pref_str:<12} | {ic_f:<8.4f} | {n_f:<11} | {u_f:<10} | {ic_d:<8.4f} | {n_d:<11} | {u_d}")

# También ordenar por IC de dbbi
results_dbbi = sorted(results, key=lambda x: x[1], reverse=True)
print(f"\nTop 10 particiones por Índice de Coincidencia (IC) en DBBI:\n")
for rank, (ic_f, ic_d, pref, n_f, n_d, u_f, u_d) in enumerate(results_dbbi[:10], 1):
    pref_str = "".join(sorted(pref))
    print(f"{rank:<5} | {pref_str:<12} | {ic_d:<8.4f} | {n_d:<11} | {u_d:<10} | {ic_f:<8.4f} | {n_f:<11} | {u_f}")

