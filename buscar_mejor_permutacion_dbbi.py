import itertools
import time

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
letters = "abcdefghi"

print("Escaneando las 362,880 (9!) permutaciones de a..i en dígitos...")
t0 = time.time()

best_ratio = 0
best_results = []

# Try mapping a..i to permutations of (1..9)
# Also what if one digit is '0'? That would be 10 P 9 = 3,628,800.
# First test standard 1..9 permutations:
count = 0
for perm in itertools.permutations("123456789"):
    count += 1
    # Build translate table
    # perm maps 'a'->perm[0], 'b'->perm[1], ...
    table = str.maketrans("abcdefghi", "".join(perm))
    digs = dbbi.translate(table)
    try:
        n = int(digs)
        h = hex(n)[2:]
        if len(h) % 2 != 0: h = '0' + h
        b = bytes.fromhex(h)
        printable = sum(1 for byte in b if 32 <= byte <= 126)
        ratio = printable / len(b)
        if ratio > best_ratio:
            best_ratio = ratio
            text = "".join([chr(byte) if 32 <= byte <= 126 else "." for byte in b])
            best_results.append((ratio, "".join(perm), text, b))
            print(f"[{count:6d}] Nuevo récord ratio={ratio:.2f} | perm={''.join(perm)} | text=\"{text}\"")
    except Exception:
        pass

t1 = time.time()
print(f"\nEscaneo completado en {t1-t0:.2f}s ({count} permutaciones evaluadas).")
print(f"Mejor ratio alcanzado: {best_ratio:.2f}")

# Sort and display top 5
print("\n--- TOP 5 MEJORES PERMUTACIONES ---")
for r, p, txt, raw in sorted(best_results, key=lambda x: x[0], reverse=True)[:5]:
    print(f"Ratio {r:.2f} | Perm {p} | Text: \"{txt}\"")

