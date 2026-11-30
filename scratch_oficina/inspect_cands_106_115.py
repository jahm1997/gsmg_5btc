# -*- coding: utf-8 -*-
from pathlib import Path
base = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

for fname in [
    'experimento_106_segmento_pata_madriguera.py',
    'experimento_110_segmento_pata.py',
    'experimento_112_opciones_conejo.py',
    'experimento_113_conejo_130bits.py',
    'experimento_114_carroll_orwell_espejos_not.py',
    'experimento_114_split_b.py',
    'experimento_115_asalto_total_salph_inner.py',
    'experimento_115_tres_vias.py'
]:
    p = base / fname
    if p.exists():
        print(f"=== {fname} ===")
        lines = p.read_text(encoding='utf-8', errors='ignore').splitlines()
        for idx, line in enumerate(lines):
            if any(k in line for k in ['candidates =', 'cands =', 'candidates.append', 'cands[', 'try_decrypt', 'try_dec']):
                for l in lines[max(0, idx-2):min(len(lines), idx+15)]:
                    print("  ", l)
                print("  " + "."*30)
                break
