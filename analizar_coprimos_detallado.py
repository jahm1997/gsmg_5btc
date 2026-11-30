import math

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
assert len(dbbi) == 91

# Indices 1-based no coprimos a 91:
mult7 = [i for i in range(1, 92) if i % 7 == 0]
mult13 = [i for i in range(1, 92) if i % 13 == 0]
no_coprimes = sorted(list(set(mult7 + mult13)))
coprimes = [i for i in range(1, 92) if math.gcd(i, 91) == 1]

print(f"Total multiplos de 7: {len(mult7)}")
chars_m7 = "".join(dbbi[i-1] for i in mult7)
print(f"Letras en multiplos de 7 (13 letras): {chars_m7}")

print(f"\nTotal multiplos de 13: {len(mult13)}")
chars_m13 = "".join(dbbi[i-1] for i in mult13)
print(f"Letras en multiplos de 13 (7 letras): {chars_m13}")

chars_no_coprimes = "".join(dbbi[i-1] for i in no_coprimes)
print(f"\nLetras no coprimas (19 letras): {chars_no_coprimes}")

chars_coprimes = "".join(dbbi[i-1] for i in coprimes)
print(f"\nLetras coprimas (72 letras = phi(91)): {chars_coprimes}")
print(f"Longitud coprimas: {len(chars_coprimes)}")

# Analicemos las 13 letras en múltiplos de 7:
# Mapeo a números (1..9):
std_map = {chr(ord('a') + i): i + 1 for i in range(9)}
nums_m7 = [std_map[c] for c in chars_m7]
print("Numeros de chars_m7:", nums_m7)
print("Suma de chars_m7:", sum(nums_m7))

nums_m13 = [std_map[c] for c in chars_m13]
print("Numeros de chars_m13:", nums_m13)
print("Suma de chars_m13:", sum(nums_m13))

