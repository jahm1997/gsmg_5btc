import json
from collections import Counter

with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r") as f:
    faed = json.load(f)["faed"]

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0: return False
    return True

primes_570 = [i for i in range(1, 571) if is_prime(i)]
print(f"Total primes <= 570: {len(primes_570)}")

chars_1based = "".join(faed[p-1] for p in primes_570)
chars_0based = "".join(faed[p] for p in primes_570 if p < len(faed))

print("Chars at prime pos (1-based, 104 chars):")
print(chars_1based)

print("\nChars at prime pos (0-based, 104 chars):")
print(chars_0based)

print("\nFreq 1-based:", sorted(Counter(chars_1based).items()))

# Tokenize faed
tokens = []
i = 0
while i < len(faed):
    c = faed[i]
    if c in ('g', 'i'):
        tokens.append(c + faed[i+1])
        i += 2
    else:
        tokens.append(c)
        i += 1

print(f"\nTotal tokens: {len(tokens)}")

# Tokens at prime indices in token space (primes <= 436)
primes_436 = [i for i in range(1, 437) if is_prime(i)]
print(f"Total primes <= 436: {len(primes_436)}")

toks_prime_1based = [tokens[p-1] for p in primes_436]
toks_prime_0based = [tokens[p] for p in primes_436 if p < len(tokens)]
print(f"Tokens at prime pos (1-based, {len(toks_prime_1based)} tokens):")
print("-".join(toks_prime_1based[:30]), "...")

# Check what abba1 is
abba1 = "10110110011111111001101101011001101101100111111110011011010110011011011001111111100110110101100110110110"
print(f"abba1 len: {len(abba1)}")
