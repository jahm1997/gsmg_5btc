#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VERIFICACIÓN EXPERIMENTAL EN CÓDIGO DE LAS HIPÓTESIS:
1. Combinatoria: 7! = 35 * 6 * 24 = C(7,3) * 3! * 4! = 5040
2. Máscara de 91 bits de matrixsumlist (104 - 13 = 91)
3. Conteo de 1s (56) y 0s (35 = B)
4. Extracción de los 24 bits en posiciones primas
5. Desplazamiento circular de 35 mod 24 = 11 posiciones
6. Comparación contra la máscara cromática Génesis (24) -> 6 diferencias (Y = 6)
7. Caracteres de las 6 discordancias -> suma = 32
8. Caracteres de las 18 supervivientes -> suma = 95 (32 + 95 = 127)
"""

import json

# 1. Combinatoria
import math
c7_3 = math.comb(7, 3)
fact_3 = math.factorial(3)
fact_4 = math.factorial(4)
prod = c7_3 * fact_3 * fact_4
print(f"=== 1. VERIFICACIÓN COMBINATORIA ===")
print(f"C(7,3) = {c7_3}")
print(f"3!     = {fact_3}")
print(f"4!     = {fact_4}")
print(f"C(7,3) * 3! * 4! = {c7_3} * {fact_3} * {fact_4} = {prod}")
print(f"7! = {math.factorial(7)} -> Coincide: {prod == math.factorial(7)}\n")

# 2. Máscara de 91 bits de matrixsumlist
word = "matrixsumlist"
bits_91 = []
for c in word:
    b8 = f"{ord(c):08b}"
    b7 = b8[1:] # Quitar MSB (bit 0)
    bits_91.extend([int(x) for x in b7])

print(f"=== 2. MÁSCARA DE 91 BITS (104 - 13 = 91) ===")
print(f"Longitud de máscara: {len(bits_91)}")
ones = sum(bits_91)
zeros = len(bits_91) - ones
print(f"Unos (conservar): {ones} (¿56 = 8 * 7? {ones == 56})")
print(f"Ceros (borrar):   {zeros} (¿35 = B? {zeros == 35})\n")

# 3. Superposición sobre dbbi
dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
kept_chars = [dbbi[i] for i in range(91) if bits_91[i] == 1]
del_chars = [dbbi[i] for i in range(91) if bits_91[i] == 0]

print(f"=== 3. CARACTERES CONSERVADOS Y ELIMINADOS ===")
print(f"Conservados ({len(kept_chars)}): {''.join(kept_chars)}")
print(f"Eliminados  ({len(del_chars)}):  {''.join(del_chars)}\n")

# 4. Extracción en las 24 posiciones primas
def is_prime(n):
    if n < 2: return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0: return False
    return True

primes_91 = [p for p in range(1, 92) if is_prime(p)] # 1-indexed

mask_at_primes = [bits_91[p - 1] for p in primes_91]
mask_primes_str = "".join(str(b) for b in mask_at_primes)
print(f"=== 4. MÁSCARA EN LAS 24 POSICIONES PRIMAS ===")
print(f"Máscara prima: {mask_primes_str}")

# Génesis cromática (24 celdas)
genesis_mask_str = "111101110011110110010010"
print(f"Génesis mask:  {genesis_mask_str}\n")

# 5. Desplazamiento circular de 35 mod 24 = 11
shift = 35 % 24 # 11
# Desplazar 11 lugares hacia adelante:
# Si desplazamos hacia adelante en lectura circular:
# i -> (i + shift) % 24 o rotación a la izquierda / derecha
# Probemos ambas rotaciones:
rot_left_11 = mask_primes_str[11:] + mask_primes_str[:11]
rot_right_11 = mask_primes_str[-11:] + mask_primes_str[:-11]

print(f"=== 5. DESPLAZAMIENTOS CIRCULARES (35 mod 24 = 11) ===")
print(f"Génesis:       {genesis_mask_str}")
print(f"Rot left 11:   {rot_left_11}")
diffs_left = [i for i in range(24) if rot_left_11[i] != genesis_mask_str[i]]
print(f"Diferencias con Rot Left 11 ({len(diffs_left)}): {diffs_left}")

print(f"Rot right 11:  {rot_right_11}")
diffs_right = [i for i in range(24) if rot_right_11[i] != genesis_mask_str[i]]
print(f"Diferencias con Rot Right 11 ({len(diffs_right)}): {diffs_right}")

# Comparar con la cadena propuesta por el usuario:
user_moved = "101000111011110110011110"
diffs_user = [i for i in range(24) if user_moved[i] != genesis_mask_str[i]]
print(f"\nCadena del usuario: {user_moved}")
print(f"Diferencias usuario ({len(diffs_user)}): {diffs_user}")
print(f"¿Exactamente 6 diferencias?: {len(diffs_user) == 6}")

# 6. Caracteres y valores de las 6 discordancias vs 18 supervivientes
chars_24 = [dbbi[p - 1] for p in primes_91]
val_map = {'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 5, 'f': 7, 'g': 11, 'h': 13, 'i': 17}

disc_chars = [chars_24[i] for i in diffs_user]
disc_vals = [val_map[c] for c in disc_chars]
print(f"\n=== 6. CARACTERES EN LAS 6 DISCORDANCIAS ===")
print(f"Posiciones discordantes (1-indexed en 24): {[i+1 for i in diffs_user]}")
print(f"Caracteres discordantes: {disc_chars}")
print(f"Valores discordantes:    {disc_vals} -> Suma = {sum(disc_vals)}")

surv_chars = [chars_24[i] for i in range(24) if i not in diffs_user]
surv_vals = [val_map[c] for c in surv_chars]
print(f"\nCaracteres supervivientes (18): {''.join(surv_chars)}")
print(f"Valores supervivientes: {surv_vals} -> Suma = {sum(surv_vals)}")
print(f"Suma total: {sum(disc_vals)} + {sum(surv_vals)} = {sum(disc_vals) + sum(surv_vals)} (¿127? {sum(disc_vals) + sum(surv_vals) == 127})")

