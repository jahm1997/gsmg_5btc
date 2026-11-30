prime_chars_24 = "bbbbbgaehgbhhfffccecebia"
assert len(prime_chars_24) == 24

target_yellowblue = "573277278320683859604837" # 24 digits!
assert len(target_yellowblue) == 24

print("Comparación de los 24 caracteres primos con los 24 dígitos de 'yellowblue':")
print("-------------------------------------------------------------------------")
print(f"dbbi 24 primes:   {' '.join(prime_chars_24)}")
print(f"yellowblue dec:   {' '.join(target_yellowblue)}")

# Look at unique letters in prime_chars_24
# 'b': 7, 'c': 3, 'f': 3, 'e': 3, 'h': 3, 'g': 2, 'a': 2, 'i': 1
from collections import Counter
print("\nFrecuencias en prime_chars_24:", Counter(prime_chars_24))
print("Frecuencias en yellowblue:", Counter(target_yellowblue))

# Check if there is an exact mapping or difference
# Let's inspect per-position comparison
for i in range(24):
    ch = prime_chars_24[i]
    dig = int(target_yellowblue[i])
    print(f"Pos {i+1:02d} | Char '{ch}' | Target digit: {dig}")

