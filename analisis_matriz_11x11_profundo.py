import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    d = json.load(f)

dbbi = d["dbbi"]
faed = d["faed"]
full = dbbi + faed

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_661 = [p for p in range(1, 662) if is_prime(p)]
chars_1based = "".join(full[p - 1] for p in primes_661)

# Convert a..i to 1..9
M = {c: i+1 for i, c in enumerate("abcdefghi")}
nums = [M[c] for c in chars_1based]

print("=== MATRIZ 11x11 DE PRIMOS (1-based) ===")
rows = [nums[r*11:(r+1)*11] for r in range(11)]
for r, row in enumerate(rows):
    row_chars = chars_1based[r*11:(r+1)*11]
    print(f"Fila {r+1:2d}: {' '.join(row_chars)}  -> sum={sum(row):3d}")

print("\n--- SUMA DE COLUMNAS ---")
col_sums = [sum(rows[r][c] for r in range(11)) for c in range(11)]
print("Column sums:", col_sums)
print("Diagonal 1 sum:", sum(rows[i][i] for i in range(11)))
print("Diagonal 2 sum:", sum(rows[i][10-i] for i in range(11)))

# Check frequencies
from collections import Counter
cnt = Counter(chars_1based)
print("\nFrecuencias de letras:", sorted(cnt.items()))

# What about 0-based primes?
chars_0based = "".join(full[p] for p in primes_661 if p < len(full))
nums_0 = [M[c] for c in chars_0based]
print("\n=== MATRIZ 11x11 DE PRIMOS (0-based, len 120) ===")
print("Frecuencias 0-based:", sorted(Counter(chars_0based).items()))

