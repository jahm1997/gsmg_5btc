#!/usr/bin/env python3
"""
Experimento 367 — Auditoría Matemática de Alcanzabilidad de M91 restringido a dbbi in {a..i}.

Objetivo:
1. Para cada posición k in [0..90]:
   Calcular qué subconjunto de 9 letras de A..Z se PUEDE generar con:
     (dbbi_val - M91_val) mod 26, donde dbbi_val in [0..8] ('a'..'i')
     y con (dbbi_val + M91_val) mod 26
     y con (M91_val - dbbi_val) mod 26
2. Verificar si las letras de un mensaje objetivo en inglés (por ejemplo "vic", "victor", "victory",
   o una instrucción completa) eran matemáticamente IMPOSIBLES en ciertas posiciones bajo 'a'..'i',
   obligando al autor a:
   a) Usar esas posiciones intermedias como padding/nulos.
   b) Aplicar mod 9 o un desplazamiento (+9, +18) para saltar el cuello de botella.
   c) Escribir caracteres solo en posiciones específicas (steganografía por posiciones válidas).
"""

import sys

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

assert len(M91) == 91
assert len(DBBI) == 91

print("=" * 90)
print("EXPERIMENTO 367: ANÁLISIS DE ALCANZABILIDAD DE M91 CON DBBI EN {'a'..'i'}")
print("=" * 90)

# 1. Analizar pos 0 a 27 (tramo inicial que contiene VIC y YOUWON)
print("\n--- Tramo 0 a 27 (Descubrimiento de VIC y YOUWON) ---")
print(f"{'Pos':<4} {'M91':<5} {'dbbi':<6} {'(dbbi-M)mod26':<15} {'Letras alcanzables desde M91 con a..i'}")
print("-" * 90)

for k in range(28):
    m_char = M91[k]
    d_char = DBBI[k]
    m_val = ord(m_char) - ord('A')
    d_val = ord(d_char) - ord('a')
    
    diff_mod26 = (d_val - m_val) % 26
    diff_char = chr(diff_mod26 + ord('a'))
    
    # Letras alcanzables con d_val in [0..8]
    alcanzables = [(d - m_val) % 26 for d in range(9)]
    alcanzables_str = "".join(chr(c + ord('a')) for c in alcanzables)
    
    marker = ""
    if k in (1, 4, 21):
        marker = f" <-- VIC [{diff_char.upper()}]"
    elif 22 <= k <= 27:
        marker = f" <-- YOUWON [{diff_char.upper()}]"
        
    print(f"{k:<4} {m_char} ({m_val:02d}) {d_char} ({d_val:02d}) {diff_char} ({diff_mod26:02d}){'':<7} [{alcanzables_str}]{marker}")

# 2. Verificar la imposibilidad matemática planteada:
print("\n--- Comprobación de Imposibilidad en Posiciones 2 y 3 ---")
# En pos 2: M91[2] = 'C' (2). Letras alcanzables:
m2 = ord(M91[2]) - ord('A')
alc2 = [(d - m2) % 26 for d in range(9)]
print(f"Pos 2 (M91='C'): Alcanzables = {[chr(c+ord('a')) for c in alc2]}. ¿Está 'i'?: {'i' in [chr(c+ord('a')) for c in alc2]}")

# En pos 3: M91[3] = 'A' (0). Letras alcanzables:
m3 = ord(M91[3]) - ord('A')
alc3 = [(d - m3) % 26 for d in range(9)]
print(f"Pos 3 (M91='A'): Alcanzables = {[chr(c+ord('a')) for c in alc3]}. ¿Está 'c'?: {'c' in [chr(c+ord('a')) for c in alc3]}")

# 3. ¿Qué pasa si el mensaje original era un texto continuo y el autor eligió dbbi[k] = (P[k] + M91[k]) mod 9?
print("\n--- Hipótesis de Cifrado Dual: dbbi[k] = (P[k] + M91[k]) mod 9 ---")
# Si dbbi[k] in [0..8] es el residuo mod 9 de (P[k] + M91[k]):
# Entonces P[k] mod 9 = (dbbi[k] - M91[k]) mod 9
print(f"{'Pos':<4} {'M91':<5} {'dbbi':<6} {'(dbbi - M91) mod 9':<20} {'(dbbi - M91) mod 26'}")
for k in range(28):
    m_val = ord(M91[k]) - ord('A')
    d_val = ord(DBBI[k]) - ord('a')
    res_mod9 = (d_val - m_val) % 9
    res_mod26 = (d_val - m_val) % 26
    print(f"{k:<4} {M91[k]:<5} {DBBI[k]:<6} {res_mod9:<20} {chr(res_mod26 + ord('a'))}")

