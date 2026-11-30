import json

with open('puzzles/gsmg_5btc/bloques_salphaseion.json') as f:
    bloques = json.load(f)

faed = bloques['faed']
print(f"Longitud de faed: {len(faed)}")

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

prime_digits = set('bceg') # 2, 3, 5, 7
comp_digits = set('adfhi') # 1, 4, 6, 8, 9

# 1. Total primes in 1..570
primes_570 = [i for i in range(1, len(faed) + 1) if is_prime(i)]
print(f"Total indices primos en 1..570: {len(primes_570)}")

# 2. Total prime digits vs composite digits in entire faed
all_prime_digits = [c for c in faed if c in prime_digits]
all_comp_digits = [c for c in faed if c in comp_digits]
print(f"Total digitos primos en faed: {len(all_prime_digits)}")
print(f"Total digitos compuestos en faed: {len(all_comp_digits)}")

# 3. Characters of faed at prime positions (1..570)
chars_at_primes = [faed[p-1] for p in primes_570]
primes_at_primes = [c for c in chars_at_primes if c in prime_digits]
comps_at_primes = [c for c in chars_at_primes if c in comp_digits]
print(f"En posiciones primas ({len(chars_at_primes)} chars):")
print(f"   Digitos primos: {len(primes_at_primes)}")
print(f"   Digitos compuestos: {len(comps_at_primes)}")

# 4. Frequencies of each letter in faed
from collections import Counter
print("\nFrecuencias de letras en faed:")
for k, v in sorted(Counter(faed).items()):
    print(f"  {k} ({'primo' if k in prime_digits else 'compuesto'}): {v} ({v/len(faed)*100:.1f}%)")

