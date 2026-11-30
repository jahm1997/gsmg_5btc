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
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_661 = [p for p in range(1, 662) if is_prime(p)]
prime_chars = "".join(full[p - 1] for p in primes_661)

grid = [list(prime_chars[r*11:(r+1)*11]) for r in range(11)]

for letter in "abcdefghi":
    print(f"\n=== ISOLATING LETTER '{letter.upper()}' (count = {sum(row.count(letter) for row in grid)}) ===")
    for r in range(11):
        row_str = "".join(" #" if grid[r][c] == letter else " ." for c in range(11))
        print(f"  {row_str}")

