import json

d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
faed = d['faed']
assert len(faed) == 570

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_570 = [i for i in range(1, 571) if is_prime(i)]
assert len(primes_570) == 104

# 104 prime characters in faed
faed_primes_104 = "".join([faed[p - 1] for p in primes_570])
print(f"104 Caracteres Primos de faed (len {len(faed_primes_104)}):")
print(faed_primes_104)

abba1 = (
    "abbabbababbaaaababbbabaaabbbaabaabbabaababbbbaaaabbbaabbabbbabab"
    "abbabbababbabbaaabbabaababbbaabbabbbabaa"
)
assert len(abba1) == 104

# Convert abba1 to bits: 'a'->'0', 'b'->'1'
abba1_bits = "".join(['0' if c == 'a' else '1' for c in abba1])

print("\n--- Cruce de los 104 Primos de faed con los 104 Bits de abba1 ---")
# Separate faed prime characters where abba1 has '1' vs '0'
chars_on_1 = [faed_primes_104[i] for i in range(104) if abba1_bits[i] == '1']
chars_on_0 = [faed_primes_104[i] for i in range(104) if abba1_bits[i] == '0']

primes_on_1 = [primes_570[i] for i in range(104) if abba1_bits[i] == '1']
primes_on_0 = [primes_570[i] for i in range(104) if abba1_bits[i] == '0']

print(f"Donde abba1 tiene '1' ({len(chars_on_1)} caracteres): {''.join(chars_on_1)}")
print(f"Donde abba1 tiene '0' ({len(chars_on_0)} caracteres): {''.join(chars_on_0)}")

from collections import Counter
print("\nFrecuencias en '1':", dict(sorted(Counter(chars_on_1).items())))
print("Frecuencias en '0':", dict(sorted(Counter(chars_on_0).items())))

# Check numeric sums under prime mapping
val_map = {'a':0, 'b':1, 'c':2, 'd':3, 'e':5, 'f':7, 'g':11, 'h':13, 'i':17}
sum_1 = sum(val_map[c] for c in chars_on_1)
sum_0 = sum(val_map[c] for c in chars_on_0)
print(f"\nSuma en '1': {sum_1}")
print(f"Suma en '0': {sum_0}")
print(f"Suma total:  {sum_1 + sum_0}")
