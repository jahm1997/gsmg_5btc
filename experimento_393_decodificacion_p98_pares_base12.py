# experimento_393_decodificacion_p98_pares_base12.py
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

# Probemos la hipotesis de pares: 89 tokens son 44 pares + 1 sobrante (o 1 prefijo + 44 pares)
# Un par (x, y) en base 12 da un valor: x * 12 + y
# Con 12 simbolos, hay 12! permutaciones posibles de asignacion de digitos 0..11.
# Pero las frecuencias de letras en ingles nos dicen que el simbolo mas frecuente (freq 22 y 21)
# debe corresponder a espacios o letras como E, T, A, O, I, N.
# En ASCII:
# Espacio = 32 = 2 * 12 + 8
# 'e' = 101 = 8 * 12 + 5
# 't' = 116 = 9 * 12 + 8
# 'a' = 97  = 8 * 12 + 1
# 'o' = 111 = 9 * 12 + 3

print("Frecuencias de los 12 tokens:")
for i, d in enumerate(distinct):
    print(f"Index {i:2d}: Token {d} count {tokens.count(d)}")

# Probemos tambien convertir la secuencia entera de 89 digitos duodecimales a un entero N:
# y luego n.to_bytes((n.bit_length() + 7) // 8, 'big'):
# Hay asignaciones canonicas de los 12 simbolos:
# 1) Orden alfabetico de las cadenas: (1,), (2,), (3,), (4,), (5,), (6,), (7,2), (7,5), (7,6), (7,7), (8,), (9,8)
# 2) Orden por frecuencia
# 3) Asignacion directa segun el tablero VIC de Fase 3.2

syms_alphabetical = sorted(distinct, key=lambda t: str(t))
print("\nAsignacion alfabetica:")
for idx, sym in enumerate(syms_alphabetical):
    print(f"Val {idx:2d} -> {sym}")

sym_to_val_alpha = {sym: idx for idx, sym in enumerate(syms_alphabetical)}
digits_alpha = [sym_to_val_alpha[t] for t in tokens]

# Convertir a entero en base 12:
n_big = 0
for d in digits_alpha:
    n_big = n_big * 12 + d

bytes_val = n_big.to_bytes((n_big.bit_length() + 7) // 8, 'big')
print(f"\nValor big-endian como bytes ({len(bytes_val)} bytes):")
print(bytes_val.hex())
try:
    print("ASCII:", bytes_val.decode('ascii'))
except:
    print("ASCII: No decodificable directamente")

