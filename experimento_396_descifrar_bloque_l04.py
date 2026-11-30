# experimento_396_descifrar_bloque_l04.py
import sys
import os

base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
pt_path = os.path.join(base, "pt_phase32_completo_raw.bin")

with open(pt_path, "rb") as f:
    data = f.read()

lines = data.split(b"\n")
l04 = lines[4].strip()
print(f"Longitud de L04 raw: {len(l04)} bytes")

# En experimentos previos se descifro L04 usando Beaufort con clave THEMATRIXHASYOU y conversion EBCDIC
# Veamos como se descifro en experimento_376 o en scripts previos de fase 3.2
from Crypto.Cipher import AES

# Busquemos en los scripts de fase 3.2 como se proceso L04
with open(os.path.join(base, "experimento_376_bloque1539_transcripcion.py"), "r", encoding="utf-8") as f:
    code = f.read()

print("Fragmento de exp 376:")
print(code[:600])

