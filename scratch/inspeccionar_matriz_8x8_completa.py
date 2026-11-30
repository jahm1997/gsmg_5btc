import string

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
assert len(tail_64) == 64

# Build rows and cols
rows = [tail_64[i*8:(i+1)*8] for i in range(8)]
cols = [''.join(tail_64[r*8 + c] for r in range(8)) for c in range(8)]
diag1 = ''.join(tail_64[i*8 + i] for i in range(8))
diag2 = ''.join(tail_64[i*8 + (7-i)] for i in range(8))

print("=== 1. FILAS (ROWS) ===")
for r_idx, r in enumerate(rows):
    print(f"Fila {r_idx}: {r}  |  Rev: {r[::-1]}")

print("\n=== 2. COLUMNAS (COLS) ===")
for c_idx, c in enumerate(cols):
    print(f"Col  {c_idx}: {c}  |  Rev: {c[::-1]}")

print("\n=== 3. DIAGONALES ===")
print(f"Diag Principal (TL-BR): {diag1}  |  Rev: {diag1[::-1]}")
print(f"Diag Secundaria (TR-BL): {diag2}  |  Rev: {diag2[::-1]}")

# Dictionary scan on rows, cols, diags, reversals
words_known = [
    "desk", "gsmg", "smg", "jrk", "jrkva", "you", "won", "vic", "key", "half", "lucy",
    "btc", "coin", "yin", "yang", "dan", "fan", "pan", "war", "raw", "red", "bed", "bad",
    "man", "net", "web", "cat", "dog", "fox", "box", "hex", "bit", "byte", "sad", "king",
    "queen", "rook", "pawn", "fresco", "fubcd", "civ", "math", "god", "seed", "door"
]

print("\n=== 4. PALABRAS Y FRAGMENTOS DETECTADOS ===")
all_lines = []
for idx, r in enumerate(rows):
    all_lines.append((f"Fila {idx}", r))
    all_lines.append((f"Fila {idx} Rev", r[::-1]))
for idx, c in enumerate(cols):
    all_lines.append((f"Col {idx}", c))
    all_lines.append((f"Col {idx} Rev", c[::-1]))
all_lines.append(("Diag1", diag1))
all_lines.append(("Diag1 Rev", diag1[::-1]))
all_lines.append(("Diag2", diag2))
all_lines.append(("Diag2 Rev", diag2[::-1]))

for label, text in all_lines:
    matches = []
    for w in words_known:
        if w in text:
            matches.append(w)
    # Check 3+ letter words
    print(f"{label:12s}: {text} -> Hallazgos: {matches if matches else '---'}")
