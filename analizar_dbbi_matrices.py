import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    d = json.load(f)
dbbi = d["dbbi"]

print("=== DBBI COMO 7 FILAS x 13 COLUMNAS ===")
rows7 = [dbbi[i*13:(i+1)*13] for i in range(7)]
for idx, r in enumerate(rows7):
    print(f"Fila {idx}: {r}")

print("\n=== LECTURA POR COLUMNAS (13 columnas de 7 caracteres) ===")
cols13 = [''.join(rows7[r][c] for r in range(7)) for c in range(13)]
for idx, col in enumerate(cols13):
    primes = ''.join('1' if ch in 'bceg' else '0' for ch in col)
    val_msb = int(primes, 2)
    val_lsb = int(primes[::-1], 2)
    print(f"Col {idx:2d}: {col} | Primos: {primes} | MSB: {val_msb:3d} ({chr(val_msb) if 32<=val_msb<127 else '·'}) | LSB: {val_lsb:3d} ({chr(val_lsb) if 32<=val_lsb<127 else '·'})")

print("\n=== LECTURA DE 13 FILAS x 7 COLUMNAS ===")
rows13 = [dbbi[i*7:(i+1)*7] for i in range(13)]
for idx, r in enumerate(rows13):
    primes = ''.join('1' if ch in 'bceg' else '0' for ch in r)
    val_msb = int(primes, 2)
    val_lsb = int(primes[::-1], 2)
    print(f"Fila {idx:2d}: {r} | Primos: {primes} | MSB: {val_msb:3d} ({chr(val_msb) if 32<=val_msb<127 else '·'}) | LSB: {val_lsb:3d} ({chr(val_lsb) if 32<=val_lsb<127 else '·'})")

