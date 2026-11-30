# experimento_394_lectura_fase32_original.py
import sys
import os

# Busquemos los archivos de fase 3.2
base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
files = os.listdir(base)
fase32_files = [f for f in files if "phase32" in f.lower() or "fase32" in f.lower() or "p32" in f.lower()]
print("Archivos de Fase 3.2 encontrados:")
for f in fase32_files:
    p = os.path.join(base, f)
    print(f"  {f} ({os.path.getsize(p)} bytes)")

# Leamos el contenido de pt_phase32 si existe
pt_path = os.path.join(base, "pt_phase32.txt")
if not os.path.exists(pt_path):
    pt_path = os.path.join(base, "pt_fase32.txt")

if os.path.exists(pt_path):
    with open(pt_path, "rb") as f:
        data = f.read()
    print(f"\nLeidos {len(data)} bytes de {pt_path}:")
    print(data[:300])
    print("...\nFinal:")
    print(data[-300:])
else:
    print("Buscando en subdirectorios...")

