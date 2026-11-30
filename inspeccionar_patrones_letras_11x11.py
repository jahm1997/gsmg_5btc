prime_121 = "bbbbbgaehgbhhfffccecebiagfbhgdageghhcfgigagefaaggaeehaccfibacgagiidbighfahehcbehhdfheaffhadchhcfcfhgeggfabfieefaiccbibhhc"

grid = [prime_121[i*11:(i+1)*11] for i in range(11)]

print("=== Cuadricula 11x11 Completa ===")
for r in grid:
    print(" ".join(r))

# Print bitmask for each letter 'a'..'i'
for letter in "abcdefghi":
    print(f"\n--- Patrón para la letra '{letter.upper()}' (1 = '{letter}', . = otro) ---")
    cnt = 0
    for r in grid:
        line = "".join("█ " if c == letter else ". " for c in r)
        cnt += r.count(letter)
        print(line)
    print(f"Total '{letter}': {cnt}")

# Also check inverted (vertical flip, horizontal flip)
print("\n=== Matriz Invertida Verticalmente (Upside down) ===")
for r in reversed(grid):
    print(" ".join(r))

print("\n=== Matriz Invertida Horizontalmente (Espejo) ===")
for r in grid:
    print(" ".join(reversed(r)))

