with open('puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt', 'r', encoding='utf-8') as f:
    sopa = f.read().strip()

parts = sopa.split('z')
sec0 = parts[0]
import re
m = re.search(r'([ab]{104})', sec0)
start, end = m.span()
dbbi = sec0[:start]
faed = sec0[end:]

# D=0, B=1, I=2, F=3, H=4, C=5, E=6, G=7, A=8, K=9
mapping = {'d':'0','b':'1','i':'2','f':'3','h':'4','c':'5','e':'6','g':'7','a':'8','k':'9'}

# dbbi tiene 91 caracteres (dbbi...) -> Si el primer caracter es 'd' (0), los siguientes 90 son el bloque!
print(f"dbbi[0]: {dbbi[0]} (d = 0)")
block90 = dbbi[1:]
print(f"block90 len: {len(block90)}")
print(f"block90: {block90}")

# faed tiene 570 caracteres: los primeros 98 y luego tail472 (472 caracteres!)
block98 = faed[:98]
tail472 = faed[98:]
print(f"block98 len: {len(block98)}")
print(f"tail472 len: {len(tail472)}")

# Convertir block90 con el mapeo
digits_b90 = "".join(mapping[c] for c in block90)
print(f"\nDigits block90 ({len(digits_b90)}):")
print(digits_b90)

# Sumas de matriz Genesis
r_sums = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
c_sums = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
all_sums = r_sums + c_sums
print(f"\n28 sumas Genesis: {all_sums}")

# Probar Vigenère/Beaufort numérico: (digits_b90[i] - all_sums[i % 28]) mod 10
sub_mod10 = "".join(str((int(digits_b90[i]) - all_sums[i % len(all_sums)]) % 10) for i in range(len(digits_b90)))
add_mod10 = "".join(str((int(digits_b90[i]) + all_sums[i % len(all_sums)]) % 10) for i in range(len(digits_b90)))

print("\n(block90 - matrixsumlist) mod 10:")
print(sub_mod10)
print("\n(block90 + matrixsumlist) mod 10:")
print(add_mod10)

# Probar agrupar de 2 en 2 dígitos como coordenadas Bifid o ASCII
pairs = [digits_b90[i:i+2] for i in range(0, len(digits_b90)-1, 2)]
print(f"\nPares de digitos ({len(pairs)}):")
print(pairs[:20])

# Probar si pares estan en rango ASCII 32..126
ascii_cand = "".join(chr(int(p)) if 32 <= int(p) <= 126 else "." for p in pairs)
print("ASCII de pares directos:", ascii_cand)

