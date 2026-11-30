dbbi_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed_str = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

combo = dbbi_str + faed_str
print("Longitud total combo:", len(combo)) # 661

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_661 = [i for i in range(1, 662) if is_prime(i)]
print(f"Total primos <= 661: {len(primes_661)}") # 121 = 11 x 11!

# 1-indexed prime positions
prime_chars = [combo[p - 1] for p in primes_661]
print("Caracteres en posiciones primas (121):", "".join(prime_chars))

# Form 11x11 grid
grid = [prime_chars[i*11:(i+1)*11] for i in range(11)]
print("\n=== Matriz 11x11 ===")
for r in grid:
    print(" ".join(r))

# Row strings and Col strings
rows = ["".join(r) for r in grid]
cols = ["".join(grid[r][c] for r in range(11)) for c in range(11)]
print("\nFilas:", rows)
print("Columnas:", cols)

# Also check frequencies in prime_chars
from collections import Counter
print("\nFrecuencias en la matriz 11x11:", sorted(Counter(prime_chars).items()))

