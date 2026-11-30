# -*- coding: utf-8 -*-
from pathlib import Path
base = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

def print_section(fname, start_kw, end_kw, max_lines=60):
    p = base / fname
    if not p.exists(): return
    print(f"=== {fname} ===")
    lines = p.read_text(encoding='utf-8', errors='ignore').splitlines()
    capturing = False
    count = 0
    for idx, l in enumerate(lines):
        if not capturing and any(k in l for k in start_kw):
            capturing = True
        if capturing:
            print(l)
            count += 1
            if count >= max_lines or (count > 5 and any(k in l for k in end_kw)):
                break

for fn in [
    'experimento_121_rab_bit_dualidad_completa.py',
    'experimento_122_las_tres_puertas_y_oraculo.py',
    'experimento_122_movida1_asalto_humano_salph.py',
    'experimento_123_firsthint_y_anstoo_oraculos.py',
    'experimento_123_movida2_point_to_yin_salph.py',
    'experimento_124_espacios_y_frases_soup.py',
    'experimento_124_nota_b_toe_salph.py',
    'experimento_125_involucion_h8_frases_terminales.py',
    'experimento_125_patron_sha256.py',
    'experimento_125_triangulos_91_y_dbbi.py'
]:
    print_section(fn, ['cands =', 'candidates =', 'keys =', 'cands[', 'all_candidates', 'h8_candidates'], ['def evp', 'def try_dec', 'def try_decrypt', 'oracles =', 'for form in'])
