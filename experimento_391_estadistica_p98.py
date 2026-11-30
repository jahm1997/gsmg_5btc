# experimento_391_estadistica_p98.py
from collections import Counter

P_98 = "hgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbceecfbfgfhge"

def to_digits(s):
    return [ord(c) - ord('a') + 1 for c in s]

def tokenize_vic(digits, esc1=7, esc2=9):
    tokens = []
    i = 0
    while i < len(digits):
        d = digits[i]
        if d in (esc1, esc2):
            if i + 1 < len(digits):
                tokens.append((d, digits[i+1]))
                i += 2
            else:
                tokens.append((d, None))
                i += 1
        else:
            tokens.append((d,))
            i += 1
    return tokens

tokens = tokenize_vic(to_digits(P_98))
counts = Counter(tokens)
print("Frecuencia de tokens en P_98 (89 tokens):")
for tok, c in counts.most_common():
    print(f"Token {tok}: {c} veces ({c/89*100:.1f}%)")

# Calculo de Indice de Coincidencia (IC) de P_98:
N = len(tokens)
sum_f = sum(c * (c - 1) for c in counts.values())
ic = sum_f / (N * (N - 1)) if N > 1 else 0
print(f"\nIndice de Coincidencia (IC) de P_98: {ic:.5f}")
print(f"Distintos tokens presentes en P_98: {len(counts)}")

