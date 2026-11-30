import os, re
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
exp_files = list(BASE_DIR.glob("experimento_*.py"))

numbered = []
for p in exp_files:
    m = re.match(r"^experimento_(\d+)(?:_(.*))?\.py$", p.name)
    if m:
        num = int(m.group(1))
        desc = m.group(2) or ""
        numbered.append((num, p.name, desc))

numbered.sort(key=lambda x: (x[0], x[1]))

print(f"Total numbered experimento files: {len(numbered)}")
print(f"Range: Exp {numbered[0][0]} to Exp {numbered[-1][0]}")

# Write complete list to scratch_oficina/numbered_experiments_inventory.txt
out_txt = BASE_DIR / "scratch_oficina" / "numbered_experiments_inventory.txt"
with open(out_txt, "w", encoding="utf-8") as f:
    for num, name, desc in numbered:
        f.write(f"{num:03d} | {name} | {desc}\n")

print(f"Inventory saved to {out_txt}")

# Display Exp 27 to 50
print("\n--- Next experiments to re-evaluate (Exp 27 to 50): ---")
for num, name, desc in numbered:
    if 27 <= num <= 50:
        print(f"Exp {num:03d}: {name}")
