#!/usr/bin/env python3
"""
Experimento 384 — Auditoría de Alcanzabilidad Posicional de dbbi restringido a 'a'..'i' (0..8) sobre M91.

Pregunta del Autor:
Para cada posición k de M91 (0..90):
  m = ord(M91[k]) - ord('A')
Si dbbi[k] solo puede tomar valores d in {0, 1, 2, 3, 4, 5, 6, 7, 8} ('a'..'i'):
  Letras alcanzables en Vigenere (d - m) mod 26:
    S_k = {(d - m) mod 26 : d in 0..8}
Cada posicion k SOLO PUEDE PRODUCIR 9 DE LAS 26 LETRAS DEL ALFABETO (el 34.6%).
Las otras 17 letras (el 65.4%) son MATEMÁTICAMENTE IMPOSIBLES en esa posicion bajo resta pura mod 26.

Este script:
1. Mapea la ventana de alcanzabilidad para las 91 posiciones.
2. Identifica en que posiciones una letra deseada de un mensaje en ingles exigia forzosamente:
   a) Sumar +9 o +18 (plegado mod 9).
   b) Usar la posicion como nulo/relleno.
3. Evalua la frase continua recuperada en las 91 posiciones.
"""

import sys

sys.stdout.reconfigure(encoding="utf-8")

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

assert len(M91) == 91
assert len(DBBI) == 91

print("=" * 90)
print("EXPERIMENTO 384 — ANÁLISIS DE ALCANZABILIDAD POSICIONAL DE DBBI SOBRE M91")
print("=" * 90)

print(f"{'Pos':<4} {'M91':<5} {'dbbi':<6} {'Vig (d-m)':<11} {'Letras Alcanzables con d in 0..8':<35} {'¿En rango?':<12} {'Desdoblamiento mod 9'}")
print("-" * 90)

for k in range(91):
    m_val = ord(M91[k]) - ord('A')
    d_val = ord(DBBI[k]) - ord('a')
    diff = (d_val - m_val) % 26
    diff_char = chr(diff + ord('a'))
    
    # 9 letras posibles
    alcanzables = [(d - m_val) % 26 for d in range(9)]
    alc_chars = "".join(chr(c + ord('a')) for c in alcanzables)
    
    # Opciones con +0, +9, +18
    opts = []
    for add in (0, 9, 18):
        if d_val + add < 26:
            p = (d_val + add - m_val) % 26
            opts.append(chr(p + ord('a')))
    opts_str = "/".join(opts)
    
    # Marcar si la letra actual cae directamente en las 9 alcanzables
    en_rango = diff in alcanzables
    
    # Marcador semántico
    tag = ""
    if k in (0, 3, 20):
        tag = f" <-- VIC [{diff_char.upper()}]"
    elif 21 <= k <= 26:
        tag = f" <-- YOUWON [{diff_char.upper()}]"
    elif 72 <= k <= 75:
        tag = f" <-- DESK [{diff_char.upper()}]"
    elif 80 <= k <= 89:
        tag = f" <-- SEEDS_QUICK"
        
    print(f"{k:<4} {M91[k]:<5} {DBBI[k]:<6} {diff_char:<11} [{alc_chars:<9}]{'':<20} {str(en_rango):<12} {opts_str:<12} {tag}")

print("\n" + "=" * 90)
print("FIN EXPERIMENTO 384")
print("=" * 90)

