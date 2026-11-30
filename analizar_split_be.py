dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'

parts = dbbi.split('be')
print(f"Total parts separated by 'be': {len(parts)}")
for i, p in enumerate(parts):
    print(f"Part {i+1} (len {len(p)}): {p}")

print("\n--- Analisis de frecuencias de letras en dbbi ---")
from collections import Counter
counts = Counter(dbbi)
for char, cnt in counts.most_common():
    print(f"Letra '{char}': {cnt} veces ({cnt/len(dbbi)*100:.1f}%)")

print("\n--- Analisis de 'be' como espacio delimitador ---")
# Cadena reemplazando 'be' por espacio:
spaced = dbbi.replace('be', ' ')
print(f"Spaced: '{spaced}'")

