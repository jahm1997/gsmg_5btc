import re

text25 = "HHDHILCTWVEITNCIOHEHOIORC"
print(f"Texto original (25 letras): '{text25}'")

# 1. Matriz 5x5
print("\n--- MATRIZ 5x5 (Lectura por filas) ---")
grid = [text25[i:i+5] for i in range(0, 25, 5)]
for r in grid:
    print("  ", " ".join(r))

print("\n--- MATRIZ 5x5 (Lectura por columnas) ---")
col_read = "".join("".join(grid[r][c] for r in range(5)) for c in range(5))
print("  ", col_read)

print("\n--- MATRIZ 5x5 (Lectura en espiral / transpuesta) ---")
# Diagonal principal
diag1 = "".join(grid[i][i] for i in range(5))
# Antidiagonal
diag2 = "".join(grid[i][4-i] for i in range(5))
print(f"  Diagonal 1: {diag1} | Diagonal 2: {diag2}")

# 2. Desplazamientos César / ROT 1 a 25
print("\n--- BARRIDO CÉSAR (ROT 1 a 25) ---")
for rot in range(1, 26):
    shifted = "".join(chr((ord(c) - 65 + rot) % 26 + 65) for c in text25)
    # Check if contains common words
    found = [w for w in ["THE", "AND", "YOU", "FOR", "THAT", "THIS", "WITH", "HINT", "NOTE", "KEY", "PASS"] if w in shifted]
    if found:
        print(f"  ROT-{rot:02d}: {shifted} (Contiene: {found})")

# 3. Vigenere y Beaufort con claves del puzzle
keys = ["KNOWHINT", "NOTEB", "SOVIET", "THEMATRIXHASYOU", "CAUSALITY", "LUCY", "GSMG", "THISPASSWORD"]
print("\n--- VIGENÈRE Y BEAUFORT CON CLAVES CLAVE ---")
for k in keys:
    # Vigenere decrypt: (C - K) % 26
    vig = "".join(chr((ord(c) - ord(k[i % len(k)])) % 26 + 65) for i, c in enumerate(text25))
    # Beaufort: (K - C) % 26
    beau = "".join(chr((ord(k[i % len(k)]) - ord(c)) % 26 + 65) for i, c in enumerate(text25))
    
    vig_words = [w for w in ["THE", "AND", "YOU", "FOR", "THAT", "THIS", "WITH", "HINT", "NOTE", "KEY", "PASS"] if w in vig]
    beau_words = [w for w in ["THE", "AND", "YOU", "FOR", "THAT", "THIS", "WITH", "HINT", "NOTE", "KEY", "PASS"] if w in beau]
    
    if vig_words:
        print(f"  [Vigenère con '{k}']: {vig} (Contiene: {vig_words})")
    if beau_words:
        print(f"  [Beaufort con '{k}']: {beau} (Contiene: {beau_words})")

