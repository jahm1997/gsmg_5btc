# experimento_402_dbbi_exacto.py
import sys
import os

base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Leer salphaseion
with open(os.path.join(base, "ct_salphaseion.txt"), "rb") as f:
    raw = f.read().strip()

print("Longitud raw salphaseion:", len(raw))

# Busquemos dbbi en los scripts anteriores
with open(os.path.join(base, "experimento_367_alcanzabilidad_m91.py"), "r", encoding="utf-8") as f:
    text = f.read()

import re
m = re.search(r'dbbi.*?=.*?"([a-z0-9]+)"', text, re.IGNORECASE)
if m:
    print(f"dbbi encontrado (len {len(m.group(1))}): {m.group(1)}")
else:
    # Buscar variable dbbi
    for line in text.splitlines():
        if "dbbi" in line.lower() and len(line) > 50:
            print(line[:120])

