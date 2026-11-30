# experimento_400_p98_pares_duodecimales_44bytes.py
import sys
from itertools import permutations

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
distinct = sorted(list(set(tokens)), key=lambda x: -tokens.count(x))

print(f"Tokens de P_98: {len(tokens)}")
print(f"Simbolos distintos: {len(distinct)}")

# Veamos los 12 simbolos ordenados por frecuencia:
for i, s in enumerate(distinct):
    print(f"  sym_{i:02d}: {s} (freq {tokens.count(s)})")

# Analicemos la particion de 89 tokens en pares:
# Opcion 1: primeros 88 tokens (44 pares) + 1 token residual al final
# Opcion 2: 1 token residual al inicio + 88 tokens siguientes (44 pares)

# Observemos cuales pares se repiten:
pairs_opt1 = [(tokens[i], tokens[i+1]) for i in range(0, len(tokens)-1, 2)]
pairs_opt2 = [(tokens[i], tokens[i+1]) for i in range(1, len(tokens), 2)]

from collections import Counter
c1 = Counter(pairs_opt1)
c2 = Counter(pairs_opt2)

print(f"\nOpcion 1 (44 pares): {len(c1)} pares unicos, max repeticion: {c1.most_common(3)}")
print(f"Opcion 2 (44 pares): {len(c2)} pares unicos, max repeticion: {c2.most_common(3)}")

# En ASCII imprimible (32..126):
# Un caracter 'c' vale: hi * 12 + lo
# donde hi = c // 12 y lo = c % 12
# Para c en 32..126:
# hi esta en el rango [2, 10]:
# 32 // 12 = 2
# 126 // 12 = 10
# Por lo tanto, el PRIMER elemento de cada par debe tener un digito base 12 entre 2 y 10.
# Y el SEGUNDO elemento puede estar en [0, 11].

# Veamos cuales simbolos de P_98 aparecen como primer elemento del par:
firsts_opt1 = [p[0] for p in pairs_opt1]
firsts_opt2 = [p[0] for p in pairs_opt2]

print("\nSimbolos en primera posicion de pares (Opcion 1):", Counter(firsts_opt1))
print("Simbolos en primera posicion de pares (Opcion 2):", Counter(firsts_opt2))

