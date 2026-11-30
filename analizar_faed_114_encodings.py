import os
import json

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
with open(os.path.join(base_dir, 'bloques_salphaseion.json'), 'r') as f:
    bloques = json.load(f)

faed = bloques['faed']
print(f"faed length: {len(faed)}")
print(f"faed sample: {faed[:50]}")

# Vocales y consonantes en {a..i}:
# a=vowel, b=cons, c=cons, d=cons, e=vowel, f=cons, g=cons, h=cons, i=vowel
vowels = {'a', 'e', 'i'}

# 1. Binarizacion: Vowel=1, Cons=0
b1 = "".join('1' if ch in vowels else '0' for ch in faed)
# 2. Inverso: Vowel=0, Cons=1
b0 = "".join('0' if ch in vowels else '1' for ch in faed)

# 3. Paridad numerica: impar=1, par=0
# a=1(I), b=2(P), c=3(I), d=4(P), e=5(I), f=6(P), g=7(I), h=8(P), i=9(I)
b_impar = "".join('1' if (ord(ch)-ord('a')+1)%2 != 0 else '0' for ch in faed)
b_par = "".join('0' if (ord(ch)-ord('a')+1)%2 != 0 else '1' for ch in faed)

# 4. Primos: b=2, c=3, e=5, g=7 son primos
primes = {'b', 'c', 'e', 'g'}
b_prime = "".join('1' if ch in primes else '0' for ch in faed)
b_nonprime = "".join('0' if ch in primes else '1' for ch in faed)

binaries = {
    'vowel_1': b1,
    'vowel_0': b0,
    'impar_1': b_impar,
    'par_1': b_par,
    'prime_1': b_prime,
    'nonprime_1': b_nonprime
}

# Alfabetos de 5 bits (longitud 32)
# Bacon 24 (I=J, U=V)
bacon_24 = "ABCDEFGHIKLMNOPQRSTUVWXYZ" # 24 letras + ?
# Base32 RFC 4648
base32_alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
# Bech32 Bitcoin
bech32_alpha = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
# Baudot / ITA2 letras
# 00000: NULL, 00001: E, 00010: \n, 00011: A, 00100: ' ', 00101: S, 00110: I, 00111: U,
# 01000: \r, 01001: D, 01010: R, 01011: J, 01100: N, 01101: F, 01110: C, 01111: K,
# 10000: T, 10001: Z, 10010: L, 10011: W, 10100: H, 10101: Y, 10110: P, 10111: Q,
# 11000: O, 11001: B, 11010: G, 11011: FIG, 11100: M, 11101: X, 11110: V, 11111: LET
baudot_letters = [
    '', 'E', '\n', 'A', ' ', 'S', 'I', 'U',
    '\r', 'D', 'R', 'J', 'N', 'F', 'C', 'K',
    'T', 'Z', 'L', 'W', 'H', 'Y', 'P', 'Q',
    'O', 'B', 'G', '', 'M', 'X', 'V', ''
]

print("\n" + "=" * 70)
print("DECODIFICACION DE 5 BITS DE FAED (114 SIMBOLOS)")
print("=" * 70)

for b_name, b_stream in binaries.items():
    print(f"\n--- MODO BINARIO: {b_name} ---")
    
    # Grupos de 5 bits
    chunks = [b_stream[i:i+5] for i in range(0, len(b_stream), 5)]
    val_5bit = [int(c, 2) for c in chunks]
    
    # 1. Base32
    b32_str = "".join(base32_alpha[v] for v in val_5bit)
    print(f"Base32 (114 chars): {b32_str[:60]}...")
    if "BTC" in b32_str:
        idx = b32_str.index("BTC")
        print(f"  [!] 'BTC' encontrado en Base32 pos {idx}: {b32_str[max(0, idx-10):idx+15]}")
        
    # 2. Bech32
    bech32_str = "".join(bech32_alpha[v] for v in val_5bit)
    print(f"Bech32 (114 chars): {bech32_str[:60]}...")
    if "btc" in bech32_str:
        idx = bech32_str.index("btc")
        print(f"  [!] 'btc' encontrado en Bech32 pos {idx}: {bech32_str[max(0, idx-10):idx+15]}")
        
    # 3. Bacon 24
    bacon_str = "".join(bacon_24[v] if v < len(bacon_24) else '?' for v in val_5bit)
    print(f"Bacon (114 chars):  {bacon_str[:60]}...")
    if "BTC" in bacon_str:
        idx = bacon_str.index("BTC")
        print(f"  [!] 'BTC' encontrado en Bacon pos {idx}: {bacon_str[max(0, idx-10):idx+15]}")
        
    # 4. Baudot / ITA2
    baudot_str = "".join(baudot_letters[v] if baudot_letters[v] != '' else '?' for v in val_5bit)
    print(f"Baudot (114 chars): {baudot_str[:60]}...")
    if "BTC" in baudot_str:
        idx = baudot_str.index("BTC")
        print(f"  [!] 'BTC' encontrado en Baudot pos {idx}: {baudot_str[max(0, idx-10):idx+15]}")

