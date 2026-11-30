import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    d = json.load(f)

dbbi = d["dbbi"]
faed = d["faed"]
full = dbbi + faed
print(f"full length: {len(full)} (debe ser 661)")

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

# 1-based prime positions up to 661:
primes_661 = [p for p in range(1, 662) if is_prime(p)]
print(f"Total primes <= 661: {len(primes_661)} (debe ser 121 = 11x11)")

# Extraer los caracteres de 'full' en esas 121 posiciones:
prime_chars_1based = "".join(full[p - 1] for p in primes_661)
print(f"Prime chars (1-based, len {len(prime_chars_1based)}):")
for r in range(11):
    row = prime_chars_1based[r*11:(r+1)*11]
    print(f"  Fila {r+1:2d}: {' '.join(row)}")

# 0-based prime positions:
prime_chars_0based = "".join(full[p] for p in primes_661 if p < len(full))
print(f"\nPrime chars (0-based, len {len(prime_chars_0based)}):")
for r in range(11):
    row = prime_chars_0based[r*11:(r+1)*11]
    print(f"  Fila {r+1:2d}: {' '.join(row)}")

