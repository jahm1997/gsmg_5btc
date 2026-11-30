# -*- coding: utf-8 -*-
"""Test del 'contorno fraccionario': ¿(beta * x_Q) mod p muestra sesgo o ceros? """
p  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
beta = 0x851695d49a83f8ef919bb86153cbcb16630fb68aed0a766a3ec693d68e6afa40

# clave publica #140 (compressed 03...)
x_Q = 0x1f6a332d3c5c4f2de2378c012f429cd109ba07d69690c6c701b6bb87860d6640

val = (beta * x_Q) % p
print(f"x_Q         = {hex(x_Q)}")
print(f"beta*x_Q mod p = {hex(val)}")

# distribucion de nibbles (4 bits) del valor
nib = [ (val >> (4*i)) & 0xF for i in range(64) ]
from collections import Counter
c = Counter(nib)
print("\nDistribucion de nibbles (0..15):")
print("  ", " ".join(f"{i}:{c.get(i,0)}" for i in range(16)))
ceros = c.get(0, 0)
print(f"\n  nibbles en cero: {ceros} de 64   (uniforme espera ~4)")
print(f"  => {'SESGO real' if ceros > 20 else 'SIN sesgo: uniforme'}")

# empaquetamiento de ceros al final (ultimos 8 nibbles)
cola = nib[:8]
print(f"\n  cola (nibbles bajos): {cola}")
print(f"  ceros en la cola: {cola.count(0)} de 8   (uniforme ~0.5)")

# ¿el valor es un residuo cuadratico trivial? (criterio de Euler)
es_qr = pow(val, (p-1)//2, p) == 1
print(f"\n  (beta*x_Q) es residuo cuadratico? {es_qr}  (la mitad de los valores lo son; nada especial)")
