# experimento_409_fubcdoraleth_12simbolos_p98.py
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

# 12 letras unicas del inicio de la clave VIC de Fase 3.2:
KEY12 = "FUBCDORALETH"
print(f"Clave de 12 letras: {KEY12} (len {len(KEY12)})")

# Veamos distintas ordenaciones canónicas de los 12 simbolos hacia KEY12:
# 1. Asignacion directa por orden de aparicion en P_98:
seen_order = []
for t in tokens:
    if t not in seen_order:
        seen_order.append(t)

mapping_appearance = {sym: KEY12[idx] for idx, sym in enumerate(seen_order)}
txt_appearance = "".join(mapping_appearance[t] for t in tokens)
print(f"\n1. Asignacion por orden de aparicion (len {len(txt_appearance)}):")
print(txt_appearance)

# 2. Asignacion por orden numerico del token:
# Tokens ordenados por su representacion: (1,), (2,), (3,), (4,), (5,), (6,), (7,2), (7,5), (7,6), (7,7), (8,), (9,8)
tokens_sorted_num = sorted(distinct, key=lambda t: (len(t), t))
mapping_num = {sym: KEY12[idx] for idx, sym in enumerate(tokens_sorted_num)}
txt_num = "".join(mapping_num[t] for t in tokens)
print(f"\n2. Asignacion por orden numerico natural (len {len(txt_num)}):")
print(txt_num)

# 3. Asignacion por frecuencia decreciente:
# Letras de KEY12 ordenadas por frecuencia tipica en ingles: E, T, A, O, R, L, D, H, C, U, F, B
KEY12_FREQ = "ETARLOHDCUFB"
mapping_freq = {sym: KEY12_FREQ[idx] for idx, sym in enumerate(distinct)}
txt_freq = "".join(mapping_freq[t] for t in tokens)
print(f"\n3. Asignacion por frecuencia inglesa (len {len(txt_freq)}):")
print(txt_freq)

# Busquemos palabras comunes de ingles en cada decodificacion:
words = ["THE", "AND", "FOR", "KEY", "YOU", "YIN", "YANG", "PASS", "HALF", "ONE", "TWO", "FOUR", "DOOR"]
for name, txt in [("Aparicion", txt_appearance), ("Numerico", txt_num), ("Frecuencia", txt_freq)]:
    hits = [w for w in words if w in txt]
    print(f"Hits en {name}: {hits}")

