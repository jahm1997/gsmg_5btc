# experimento_410_analisis_for_u_four.py
import sys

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
tokens_sorted_num = sorted(distinct, key=lambda t: (len(t), t))
KEY12 = "FUBCDORALETH"
mapping_num = {sym: KEY12[idx] for idx, sym in enumerate(tokens_sorted_num)}
txt_num = "".join(mapping_num[t] for t in tokens)

print(f"Texto decodificado completo:\n{txt_num}")

# Encontrar donde esta FOUR y FOR
idx_four = txt_num.find("FOUR")
print(f"\n'FOUR' encontrado en pos {idx_four}:")
print(txt_num[max(0, idx_four-20):min(len(txt_num), idx_four+30)])

# Imprimir los tokens exactos que dieron 'FOR U FOUR':
print("\nTokens y letras en ese rango:")
for k in range(idx_four - 8, idx_four + 12):
    t = tokens[k]
    letter = mapping_num[t]
    print(f"Token {k:2d}: {t} -> {letter}")

