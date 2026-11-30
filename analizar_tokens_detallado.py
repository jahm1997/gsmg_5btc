primes_24 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]
genesis_colors_24 = "BBBBYBBBYYBBBBYBBYYBYYBY"
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

prime_chars = [dbbi[p-1] for p in primes_24]

# Discordant indices: [1, 3, 5, 8, 20, 21] -> primes [3, 7, 13, 23, 73, 79]
# Surviving indices:
# Group 1: idx 0 -> prime 2, char 'b', col 'B'
# Group 2: idx 2 -> prime 5, char 'b', col 'B'
# Group 3: idx 4 -> prime 11, char 'b', col 'Y'
# Group 4: idx 6, 7 -> primes 17, 19, chars 'a', 'e', cols 'B', 'B'
# Group 5: idx 9..19 -> primes 29..71, chars 'gbhhfffccec', cols 'Y B B B Y B B Y Y B'
# Group 6: idx 22, 23 -> primes 83, 89, chars 'i', 'a', cols 'B', 'Y'

groups = [
    ("Token 1", [0]),
    ("Token 2", [2]),
    ("Token 3", [4]),
    ("Token 4", [6, 7]),
    ("Token 5", [9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]),
    ("Token 6", [22, 23])
]

print("=== ESTRUCTURA DETALLADA DE LOS 6 TOKENS DE DBBI ===")
for name, idxs in groups:
    p_sub = [primes_24[i] for i in idxs]
    c_sub = [prime_chars[i] for i in idxs]
    col_sub = [genesis_colors_24[i] for i in idxs]
    print(f"\n{name} ({len(idxs)} elementos):")
    print(f"  Primos de dbbi:   {p_sub}")
    print(f"  Caracteres:       {''.join(c_sub)}")
    print(f"  Colores Génesis:  {''.join(col_sub)} (Azules: {col_sub.count('B')}, Amarillos: {col_sub.count('Y')})")
    # Separate by colors:
    blue_chars = [c_sub[j] for j in range(len(c_sub)) if col_sub[j] == 'B']
    yellow_chars = [c_sub[j] for j in range(len(c_sub)) if col_sub[j] == 'Y']
    blue_primes = [p_sub[j] for j in range(len(p_sub)) if col_sub[j] == 'B']
    yellow_primes = [p_sub[j] for j in range(len(p_sub)) if col_sub[j] == 'Y']
    print(f"  Azules:    Primos={blue_primes} | Chars={''.join(blue_chars)}")
    print(f"  Amarillos: Primos={yellow_primes} | Chars={''.join(yellow_chars)}")

