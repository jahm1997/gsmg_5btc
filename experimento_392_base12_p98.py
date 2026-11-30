# experimento_392_base12_p98.py
import sys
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
distinct = sorted(list(set(tokens)), key=lambda x: -tokens.count(x))

print(f"Total tokens: {len(tokens)}")
print(f"Total simbolos distintos: {len(distinct)}")
for i, sym in enumerate(distinct):
    print(f"  Simbolo {i:2d}: {sym} (freq: {tokens.count(sym)})")

# Mapeemos los 12 simbolos a indices 0..11:
sym_to_val = {sym: i for i, sym in enumerate(distinct)}
val_seq = [sym_to_val[t] for t in tokens]
print(f"\nSecuencia numerica (0..11, len {len(val_seq)}):")
print(val_seq)

# Si es un numero en base 12:
# 89 digitos en base 12 tienen un valor numerico de ~ 89 * log2(12) = 89 * 3.585 = 319 bits = ~40 bytes!
# Un hash SHA256 o una clave privada SECP256k1 tiene 256 bits = 32 bytes!
# 12^72 approx 2^258!
# O si se agrupan en pares de digitos base 12:
# 12 * 12 = 144!
# ¡¡144 ES 12 x 12!!
# ¡¡EL PRODUCTO DE DOS DIGITOS BASE 12 ES EXACTAMENTE 144!!
# "144, b = 12" -> ¡¡UN DIGITO DUODECIMAL EN PARES TIENE 144 ESTADOS!!
print("\n" + "="*60)
print("RELACION DUODECIMAL 144:")
print("12^2 = 144 estados posibles por cada par de digitos!")
print("Si b = 12, entonces pares de digitos en base 12 codifican un valor en [0, 143]!")
print("Los caracteres ASCII van de 32 a 126 (todos < 144)!")
print("="*60)

