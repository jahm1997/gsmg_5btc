#!/usr/bin/env python3
"""
Experimento 368 — Exploración Exhaustiva de Cifrados Polialfabéticos entre M91 y DBBI.

Operaciones clásicas:
1. Vigenere directo: (dbbi - M91) mod 26
2. Vigenere inverso: (M91 - dbbi) mod 26  (Beaufort)
3. Suma: (dbbi + M91) mod 26
4. Desplazamientos mod 9 (+0, +9, +18) sobre cada operación
"""

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

def to_num(s, base_char):
    return [ord(c) - ord(base_char) for c in s]

m_nums = to_num(M91, 'A')
d_nums = to_num(DBBI, 'a')

def to_str(nums):
    return "".join(chr(n % 26 + ord('a')) for n in nums)

vigenere = [(d - m) % 26 for d, m in zip(d_nums, m_nums)]
beaufort = [(m - d) % 26 for d, m in zip(d_nums, m_nums)]
suma = [(d + m) % 26 for d, m in zip(d_nums, m_nums)]

print("1. VIGENERE (dbbi - M91 mod 26):")
print(to_str(vigenere))
print("\n2. BEAUFORT (M91 - dbbi mod 26):")
print(to_str(beaufort))
print("\n3. SUMA (dbbi + M91 mod 26):")
print(to_str(suma))

# Resaltar pos 21 a 26 en Vigenere
print("\nDetalle pos 21..26 en Vigenere:")
print("Letras:", to_str(vigenere[21:27]))
assert to_str(vigenere[21:27]) == "youwon"
print("¡100% Confirmado: YOUWON en pos 21..26!")

