# -*- coding: utf-8 -*-
from pathlib import Path

base = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
scripts = [
    'experimento_106_segmento_pata_madriguera.py',
    'experimento_106_texto_oculto.py',
    'experimento_107_texto_7x.py',
    'experimento_108_glifos.py',
    'experimento_109_extraer_region_oculta.py',
    'experimento_110_segmento_pata.py',
    'experimento_111_texto_crudo.py',
    'experimento_112_opciones_conejo.py',
    'experimento_113_conejo_130bits.py',
    'experimento_114_carroll_orwell_espejos_not.py',
    'experimento_114_split_b.py',
    'experimento_115_asalto_total_salph_inner.py',
    'experimento_115_tres_vias.py'
]

for s in scripts:
    p = base / s
    if p.exists():
        content = p.read_text(encoding='utf-8', errors='ignore')
        print(f"=== {s} ({len(content.splitlines())} lines) ===")
        doc = []
        for line in content.splitlines()[:25]:
            if line.strip():
                doc.append(line)
        print("\n".join(doc[:8]))
        print("-" * 50)
