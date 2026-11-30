# -*- coding: utf-8 -*-
from pathlib import Path
import glob, re

base = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
files = sorted(glob.glob(str(base / "experimento_*.py")))

for f in files:
    m = re.search(r'experimento_(\d+)_', f)
    if m:
        eid = int(m.group(1))
        if 146 <= eid <= 175:
            content = Path(f).read_text(encoding='utf-8', errors='ignore')
            c_lines = [l.strip() for l in content.splitlines() if any(k in l for k in ['cands =', 'candidates =', 'candidates.add', 'cands[', 'keys =', 'cands.add'])]
            print(f"{Path(f).name}: {len(c_lines)} cand lines")
            for cl in c_lines[:3]:
                print("   ", cl[:80])
