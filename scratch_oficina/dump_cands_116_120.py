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
    'experimento_116_geometria_91.py',
    'experimento_116_sad_board_14_columnas.py',
    'experimento_117_sad_board_cifrador_tail64.py',
    'experimento_117_validar_dbbi_triangulos.py',
    'experimento_118_chess_moves_y_faed_base9.py',
    'experimento_118_diagonal_mascara.py',
    'experimento_119_pivote_64.py',
    'experimento_119_transformaciones_visuales_conejo.py',
    'experimento_120_camino_fila7_pata_madriguera.py',
    'experimento_120_faed_95x6.py'
]:
    print_section(fn, ['cands =', 'candidates =', 'keys =', 'cands[', 'for '], ['def evp', 'def try_dec', 'def try_decrypt', 'oracles =', 'for form in'])
