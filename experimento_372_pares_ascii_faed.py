#!/usr/bin/env python3
"""
Experimento 372 — Inspección Quirúrgica de los pares ASCII en FAED alrededor de 72 79 71 (H O G).
"""

import json

with open('puzzles/gsmg_5btc/bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    bloques = json.load(f)

faed = bloques['faed']
digits = [ord(c) - ord('a') + 1 for c in faed] # 1..9
s_digits = "".join(str(d) for d in digits)

pos_hog = s_digits.find("727971")
print(f"Posición de '727971' en s_digits: {pos_hog}")

# Ver ventana de 40 dígitos antes y después
start = max(0, pos_hog - 30)
end = min(len(s_digits), pos_hog + 40)
window = s_digits[start:end]
print(f"Ventana de dígitos: {window}")

# Probar agrupar de 2 en 2 en diferentes fases
for offset in range(2):
    sub = s_digits[start + offset : end]
    pairs = [sub[i:i+2] for i in range(0, len(sub)-1, 2)]
    chars = []
    for p in pairs:
        val = int(p)
        if 32 <= val <= 126:
            chars.append(chr(val))
        else:
            chars.append(f"<{val}>")
    print(f"\nOffset {offset}: " + "".join(chars))

# Ahora buscar TODOS los pares 65..90 (A..Z) y 97..122 (a..z) en todo faed
print("\n" + "=" * 80)
print("Búsqueda de pares ASCII en faed (Offset 0 y Offset 1):")
for off in range(2):
    pairs = [s_digits[i:i+2] for i in range(off, len(s_digits)-1, 2)]
    text = []
    for p in pairs:
        val = int(p)
        if 65 <= val <= 90: # A-Z
            text.append(chr(val))
        elif 97 <= val <= 122: # a-z
            text.append(chr(val))
        elif val == 32: # espacio
            text.append(' ')
        else:
            text.append('.')
    res_str = "".join(text)
    print(f"\nOffset {off}:")
    print(res_str[:120])
    # Contar cuántas letras válidas salieron
    valid_count = sum(1 for c in res_str if c != '.')
    print(f"Letras ASCII legibles: {valid_count} de {len(pairs)} ({valid_count/len(pairs)*100:.1f}%)")

