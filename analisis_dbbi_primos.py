import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    d = json.load(f)

dbbi = d["dbbi"]

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

print(f"Longitud de dbbi: {len(dbbi)}")
print("Desglose posicion a posicion (1-based):")
for i, c in enumerate(dbbi, 1):
    ip = is_prime(i)
    if i <= 30:
        print(f"Pos {i:2d}: '{c}' {'[PRIMO]' if ip else '       '}")

prime_chars = [c for i, c in enumerate(dbbi, 1) if is_prime(i)]
comp_chars = [c for i, c in enumerate(dbbi, 1) if not is_prime(i)]

print(f"\nTotal primos en dbbi (1..91): {len(prime_chars)}")
print(f"Letras en posiciones primas: {''.join(prime_chars)}")
print(f"Total compuestos en dbbi: {len(comp_chars)}")
print(f"Letras en posiciones compuestas: {''.join(comp_chars)}")

from collections import Counter
print("\nFrecuencias en primos:", Counter(prime_chars))
print("Frecuencias en compuestos:", Counter(comp_chars))

