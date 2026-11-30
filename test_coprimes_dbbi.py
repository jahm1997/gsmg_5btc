#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analisis de coprimalidad en dbbi (91 chars) y faed (570 chars).
1. gcd(digit, index) == 1 en dbbi (1..91)
2. gcd(digit, index) == 1 en faed (1..570)
3. Las 144 posiciones coprimas de faed phi(570) = 144
"""
import math, binascii, hashlib

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
STD_MAP = {'a':1,'b':2,'c':3,'d':4,'e':5,'f':6,'g':7,'h':8,'i':9}

# En dbbi (1..91):
coprime_mask_dbbi_1 = []
coprime_mask_dbbi_0 = []
for i, ch in enumerate(DBBI):
    d = STD_MAP[ch]
    # base 1
    if math.gcd(d, i + 1) == 1:
        coprime_mask_dbbi_1.append(1)
    else:
        coprime_mask_dbbi_1.append(0)
    # base 0
    if i == 0 or math.gcd(d, i) == 1:
        coprime_mask_dbbi_0.append(1)
    else:
        coprime_mask_dbbi_0.append(0)

print(f"dbbi coprimos base 1: {sum(coprime_mask_dbbi_1)} unos de 91")
print(f"dbbi coprimos base 0: {sum(coprime_mask_dbbi_0)} unos de 91")

# Letras coprimas con 91
coprimes_to_91 = [i for i in range(1, 92) if math.gcd(i, 91) == 1]
print(f"Indices coprimos a 91: {len(coprimes_to_91)} indices (phi(91) = 72)")
chars_coprime_91 = "".join(DBBI[i-1] for i in coprimes_to_91)
print(f"Caracteres de dbbi en posiciones coprimas a 91: '{chars_coprime_91[:30]}...' (len {len(chars_coprime_91)})")

