# experimento_395_inspeccion_pt_phase32.py
import sys
import os

base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
pt_path = os.path.join(base, "pt_phase32_completo_raw.bin")

with open(pt_path, "rb") as f:
    data = f.read()

print(f"Longitud de pt_phase32_completo_raw.bin: {len(data)} bytes")
# Busquemos cadenas de texto legibles o estructura de bloques
# Imprimamos el texto dividiendo en lineas
lines = data.split(b"\n")
print(f"Total lineas por LF: {len(lines)}")
for i, line in enumerate(lines):
    try:
        decoded = line.decode('ascii')
        print(f"L{i:02d} (len {len(line)}): {decoded[:120]}")
    except:
        print(f"L{i:02d} (len {len(line)}): [BINARIO/BYTES] {line[:60].hex()}...")

