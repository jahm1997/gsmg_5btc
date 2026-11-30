"""
analisis_matematico_dbbi_faed.py
Auditoría Estricta F2/F3 sobre dbbi y faed:
1. Análisis de frontera entera y alineación a 256 bits (32 bytes) y 304 bits (38 bytes).
2. Cálculo exacto del número de dígitos necesarios para 256 bits (log10(2^256) = 77.06 dígitos).
3. Prueba de la regla M91 y la hipótesis posicional exacta sin muestreo estocástico.
"""

import math
import hashlib
import ecdsa

# 1. Propiedades algebraicas fundamentales
print("=" * 70)
print("1. PROPIEDADES ALGEBRAICAS DE DBBI (91 dígitos decimales)")
print("=" * 70)

# Un entero de 256 bits (clave privada SECP256k1 o hash crudo)
# 2^255 <= N < 2^256
min_256 = 1 << 255
max_256 = (1 << 256) - 1

print(f"Rango de 256 bits exactos (32 bytes):")
print(f" - Minimo decimal (77 digitos): {min_256}")
print(f" - Maximo decimal (78 digitos): {max_256}")
print(f" - log10(2^256) = {math.log10(1 << 256):.4f}")

# Un entero de 304 bits (38 bytes, como dbbi en modo byte)
# log10(2^304) = 91.51 dígitos!
print(f"\nRango de 304 bits (38 bytes exactos):")
print(f" - log10(2^304) = {math.log10(1 << 304):.4f} dígitos!")
print(f" -> ¡91 dígitos decimales cubren exactamente entre 301 y 303 bits (~38 bytes)!")

# Cargar dbbi
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
print(f"\nLongitud de dbbi: {len(DBBI)} caracteres.")

# Mapeo oficial de letras a dígitos (a..i -> 1..9)
L2D = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
dbbi_digitos = "".join(L2D[c] for c in DBBI)

val_base = int(dbbi_digitos)
print(f"Valor base sin ceros:")
print(f" - Decimal: {val_base}")
print(f" - Bits: {val_base.bit_length()} bits")
print(f" - Bytes: {(val_base.bit_length() + 7) // 8} bytes")
print(f" - Hex: {hex(val_base)[2:]}")

# M91
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
print(f"\nLongitud de M91: {len(M91)} caracteres.")

# Frecuencias exactas en dbbi:
from collections import Counter
counts = Counter(DBBI)
print(f"\nFrecuencias de símbolos en dbbi:")
for c in "abcdefghi":
    print(f" - '{c}' ({L2D[c]}): {counts[c]} ({counts[c]/len(DBBI)*100:.1f}%)")

# Verificación de la regla M91 determinista:
# En los experimentos de M91 se estudió: (dbbi - M91) mod 9 o mod 10 o mod 26
print("\n" + "=" * 70)
print("2. ANÁLISIS DE INTERACCIÓN DETERMINISTA DBBI <-> M91")
print("=" * 70)

diff_mod9 = []
diff_mod10 = []
diff_mod26 = []

for i in range(len(DBBI)):
    d_val = int(L2D[DBBI[i]])
    m_val = ord(M91[i]) - ord('A') + 1
    diff_mod9.append((d_val - m_val) % 9)
    diff_mod10.append((d_val - m_val) % 10)
    diff_mod26.append((d_val - m_val) % 26)

print(f"diff mod 9:  {''.join(str(x) for x in diff_mod9[:30])}...")
print(f"diff mod 10: {''.join(str(x) for x in diff_mod10[:30])}...")
print(f"diff mod 26: {''.join(chr(x + ord('a')) for x in diff_mod26[:30])}...")

