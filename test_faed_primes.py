import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r") as f:
    data = json.load(f)

faed = data["faed"]   # 570 chars
abba1 = data["abba1"] # 104 chars ('a' and 'b' -> matrixsumlist)

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_570 = [p for p in range(1, 571) if is_prime(p)]
print(f"Total primes in 570: {len(primes_570)}")

# Extract the characters of faed at the 104 prime positions (1-based)
faed_primes_1b = [faed[p - 1] for p in primes_570]
faed_primes_str = "".join(faed_primes_1b)
print(f"104 Prime chars of faed: {faed_primes_str}")

# Frequencies of the 104 prime chars
from collections import Counter
counts = Counter(faed_primes_str)
print("\nFrequencies in prime chars:", sorted(counts.items()))

# Contrast with abba1:
# In abba1, 'a'=0 and 'b'=1 (matrixsumlist)
# Let's inspect where abba1 has 'a' vs 'b'
sub_a = "".join(ch for ch, bit in zip(faed_primes_1b, abba1) if bit == 'a')
sub_b = "".join(ch for ch, bit in zip(faed_primes_1b, abba1) if bit == 'b')
print(f"\nSub-string where abba1=='a' (len {len(sub_a)}): {sub_a}")
print(f"Sub-string where abba1=='b' (len {len(sub_b)}): {sub_b}")

# Also check non-prime chars of faed (570 - 104 = 466 chars)
non_primes = [i for i in range(1, 571) if not is_prime(i)]
faed_non_primes = "".join(faed[i - 1] for i in non_primes)
print(f"\nNon-prime chars of faed (len {len(faed_non_primes)}): {faed_non_primes[:50]}...")
