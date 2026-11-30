import json
import math

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    d = json.load(f)

faed = d["faed"]
abba1 = d["abba1"]

# abba2 es "enter" en binario:
# enter = '01100101 01101110 01110100 01100101 01110010'
abba2 = "abbaabababbabbbaabbbababbbaabababbbaaba" # 40 bits

# Total bits binarios en la sopa de SalPhaseIon:
bits_144 = (abba1 + abba2).replace("a", "0").replace("b", "1")
print(f"Total bits de la sopa (abba1 + abba2): {len(bits_144)}")

# Extraer las 144 posiciones coprimas de faed (longitud 570):
coprimes_570 = [i for i in range(1, 571) if math.gcd(i, 570) == 1]
print(f"Total posiciones coprimas de faed: {len(coprimes_570)}")

# Extraer los 144 caracteres de faed en esas posiciones:
chars_coprime_faed = "".join(faed[i - 1] for i in coprimes_570)
print(f"Caracteres coprimos de faed (len {len(chars_coprime_faed)}): {chars_coprime_faed[:50]}...")

# Ahora tenemos 144 caracteres y 144 bits!
# Filtro 1: caracteres donde el bit es 1:
sel_1 = "".join(c for c, b in zip(chars_coprime_faed, bits_144) if b == '1')
sel_0 = "".join(c for c, b in zip(chars_coprime_faed, bits_144) if b == '0')
print(f"sel_1 (len {len(sel_1)}): {sel_1}")
print(f"sel_0 (len {len(sel_0)}): {sel_0}")

