import random
from collections import Counter

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'

# Prefijos {b, d}
def tokenize_bd(s):
    tokens = []
    i = 0
    while i < len(s):
        if s[i] in ('b', 'd'):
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

tokens = tokenize_bd(dbbi)
print(f"Total tokens con {{b, d}}: {len(tokens)}")
uniq = sorted(list(set(tokens)))
print(f"Tokens unicos ({len(uniq)}): {uniq}")
counts = Counter(tokens)
print("Frecuencias:", counts.most_common())

# Let's inspect the tokens sequence:
print("\nTokens en orden:")
print(" | ".join(tokens))

