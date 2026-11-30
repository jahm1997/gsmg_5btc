# -*- coding: utf-8 -*-
from pathlib import Path
import glob, re

base = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
files = sorted(glob.glob(str(base / "experimento_*.py")))

exps = {}
for f in files:
    m = re.search(r'experimento_(\d+)_', f)
    if m:
        eid = int(m.group(1))
        if 146 <= eid <= 175:
            exps.setdefault(eid, []).append(Path(f).name)

for eid in sorted(exps.keys()):
    print(f"Exp {eid:03d}: {', '.join(exps[eid])}")
