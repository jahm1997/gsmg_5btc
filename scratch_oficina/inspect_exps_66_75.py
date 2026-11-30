import os, re
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

for exp_id in range(66, 76):
    matches = list(BASE_DIR.glob(f"experimento_{exp_id:02d}_*.py")) + list(BASE_DIR.glob(f"experimento_{exp_id}_*.py"))
    if not matches:
        print(f"Exp {exp_id}: NOT FOUND")
        continue
    fpath = matches[0]
    txt = fpath.read_text(encoding="utf-8", errors="ignore")
    lines = [l for l in txt.splitlines() if l.strip()]
    header = "\n".join(lines[:12])
    print(f"==================================================")
    print(f"Exp {exp_id}: {fpath.name} ({len(lines)} lines)")
    print(header[:250])
