# -*- coding: utf-8 -*-
from pathlib import Path
base = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

scripts = [
    'experimento_116_geometria_91.py',
    'experimento_116_sad_board_14_columnas.py',
    'experimento_117_sad_board_cifrador_tail64.py',
    'experimento_117_validar_dbbi_triangulos.py',
    'experimento_118_chess_moves_y_faed_base9.py',
    'experimento_118_diagonal_mascara.py',
    'experimento_119_pivote_64.py',
    'experimento_119_transformaciones_visuales_conejo.py',
    'experimento_120_camino_fila7_pata_madriguera.py',
    'experimento_120_faed_95x6.py',
    'experimento_121_auditoria_imagenes.py',
    'experimento_121_rab_bit_dualidad_completa.py',
    'experimento_122_canal_alfa.py',
    'experimento_122_las_tres_puertas_y_oraculo.py',
    'experimento_122_movida1_asalto_humano_salph.py',
    'experimento_123_firsthint_y_anstoo_oraculos.py',
    'experimento_123_metadatos.py',
    'experimento_123_movida2_point_to_yin_salph.py',
    'experimento_124_endgame_image.py',
    'experimento_124_espacios_y_frases_soup.py',
    'experimento_124_nota_b_toe_salph.py',
    'experimento_125_involucion_h8_frases_terminales.py',
    'experimento_125_patron_sha256.py',
    'experimento_125_triangulos_91_y_dbbi.py'
]

for s in scripts:
    p = base / s
    if p.exists():
        content = p.read_text(encoding='utf-8', errors='ignore')
        has_oracle = any(k in content for k in ['Cipher', 'evaluar_candidato', 'evp', 'try_decrypt', 'try_dec'])
        print(f"=== {s} ({len(content.splitlines())} lines) -> oracle: {has_oracle} ===")
        for line in content.splitlines():
            if any(k in line for k in ['cands =', 'candidates =', 'candidates.add', 'cands[', 'keys =']):
                print("  ", line.strip()[:100])
