import json
import hashlib

# 1. Load dbbi
d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
dbbi = d['dbbi']

# 24 prime positions in 91 (1-based)
PRIMES_24 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]

# Letters at the 24 prime positions (0-based: p-1)
chars_24 = [dbbi[p-1] for p in PRIMES_24]
print("24 caracteres primos en dbbi:")
print("".join(chars_24))

# 6 Discordant indices in the 24 list (0-based)
# Primes: [3, 7, 13, 23, 73, 79] -> indices [1, 3, 5, 8, 20, 21]
discord_indices = [1, 3, 5, 8, 20, 21]
discord_chars = [chars_24[i] for i in discord_indices]
print(f"\n6 Caracteres discordantes (suman 32): {discord_chars} en índices {discord_indices}")

# 18 Surviving indices
surv_indices = [i for i in range(24) if i not in discord_indices]
surv_chars = [chars_24[i] for i in surv_indices]
print(f"18 Caracteres supervivientes (suman 95): {''.join(surv_chars)}")

# Let's test replacements:
# A) Replace 6 discordants with ' ' (space, ASCII 32)
text_with_spaces = list(chars_24)
for i in discord_indices:
    text_with_spaces[i] = ' '
str_spaces = "".join(text_with_spaces)
print(f"\nTexto con espacios (32): '{str_spaces}'")

# Split by spaces:
words_spaces = [w for w in str_spaces.split(' ') if w]
print(f"Palabras divididas por espacio 32: {words_spaces}")

# B) Replace 6 discordants with 'o' (the zero '0' as in agda/cfob)
text_with_zeros = list(chars_24)
for i in discord_indices:
    text_with_zeros[i] = 'o'
str_zeros = "".join(text_with_zeros)
print(f"\nTexto con ceros 'o' (reinsertados): '{str_zeros}'")

# C) Decimal decoding like agda/cfob: a..i -> 1..9, o -> 0
MAP_DIGITS = {chr(ord('a') + i): str(i + 1) for i in range(9)}
MAP_DIGITS['o'] = '0'

num_str = "".join(MAP_DIGITS[c] for c in str_zeros)
print(f"Número decimal generado: {num_str}")
num_int = int(num_str)
hex_val = hex(num_int)[2:]
if len(hex_val) % 2 != 0: hex_val = '0' + hex_val
print(f"Hexadecimal: {hex_val}")
try:
    ascii_res = bytes.fromhex(hex_val).decode('latin1')
    print(f"ASCII Decodificado: '{ascii_res}'")
except Exception as e:
    print("No se pudo decodificar a ASCII:", e)

