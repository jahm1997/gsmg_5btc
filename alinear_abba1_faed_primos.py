import json

with open('puzzles/gsmg_5btc/bloques_salphaseion.json') as f:
    bloques = json.load(f)

faed = bloques['faed']
abba1 = bloques['abba1']

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_570 = [i for i in range(1, len(faed) + 1) if is_prime(i)]
print(f"Total primes in faed: {len(primes_570)}")
print(f"Total bits in abba1: {len(abba1)}")

# 104 chars at prime positions of faed
faed_primes_chars = "".join(faed[p-1] for p in primes_570)
print("\nfaed at prime positions (104 chars):")
print(faed_primes_chars)

print("\nabba1 bits (104 chars):")
print(abba1)

# Let's align them
print("\nAlignment (Prime_idx, Char, abba1_bit):")
for idx, (p, c, b) in enumerate(zip(primes_570, faed_primes_chars, abba1)):
    if idx < 20 or idx > 84:
        print(f"[{idx:03d}] Prime={p:03d} faed='{c}' abba1='{b}'")
    elif idx == 20:
        print("...")

# Selection 1: where abba1 == 'b' (1)
sel_b = "".join(c for c, b in zip(faed_primes_chars, abba1) if b == 'b')
# Selection 2: where abba1 == 'a' (0)
sel_a = "".join(c for c, b in zip(faed_primes_chars, abba1) if b == 'a')

print(f"\nChars where abba1=='b' (len={len(sel_b)}): {sel_b}")
print(f"Chars where abba1=='a' (len={len(sel_a)}): {sel_a}")

