import json

with open('puzzles/gsmg_5btc/bloques_salphaseion.json') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi']

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_91 = [i for i in range(1, 92) if is_prime(i)]
print(f"Total primes in 1..91: {len(primes_91)}")
print("Primes:", primes_91)

prime_chars = "".join(dbbi[p-1] for p in primes_91)
print(f"Characters at prime positions in dbbi (len={len(prime_chars)}):")
print("'" + prime_chars + "'")

composite_chars = "".join(dbbi[i-1] for i in range(1, 92) if not is_prime(i))
print(f"Characters at composite positions in dbbi (len={len(composite_chars)}):")
print("'" + composite_chars + "'")

