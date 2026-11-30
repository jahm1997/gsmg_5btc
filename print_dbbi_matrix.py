with open("puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt") as f:
    soup = f.read().strip()

parts = soup.split("z")
part0 = parts[0]
dbbi = part0[:91]

print("=== DBBI COMO MATRIZ 7 x 13 ===")
header = "    " + " ".join(f"C{c:02d}" for c in range(13))
print(header)
header_chars = "    " + " ".join(f" {c} " for c in "matrixsumlist")
print(header_chars)
print("   +" + "---+" * 13)

primes = set("bceg")

for r in range(7):
    row_chars = dbbi[r*13:(r+1)*13]
    # Mark primes in uppercase or brackets
    formatted = " ".join(f"[{c}]" if c in primes else f" {c} " for c in row_chars)
    print(f"R{r}: {formatted}")

print("\n=== COLUMNAS DE DBBI (13 columnas de 7 letras) ===")
cols = []
matrixsumlist_str = "matrixsumlist"
for c in range(13):
    col = "".join(dbbi[r*13 + c] for r in range(7))
    cols.append(col)
    primes_count = sum(1 for ch in col if ch in primes)
    print(f"Col {c:02d} ('{matrixsumlist_str[c]}'): {col} | Primos: {primes_count}/7")
