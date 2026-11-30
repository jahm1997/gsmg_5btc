# -*- coding: utf-8 -*-
from pathlib import Path
base = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

def print_section(fname, start_kw, end_kw, max_lines=40):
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
    'experimento_126_conejo_fefefe_anatomia_salph.py',
    'experimento_126_mojibake_32.py',
    'experimento_126_tabla_dbbi_sobre_faed.py',
    'experimento_127_diagonal_iching_y_cosmic.py',
    'experimento_127_shabef_anstoo_cadena_canonica.py',
    'experimento_128_asalto_h8_point_to_yin_salph.py',
    'experimento_128_detalle1_postura_conejo.py',
    'experimento_129_detalle2_mirada_madriguera_primos.py',
    'experimento_129_ensamblaje_directo_cosmic.py',
    'experimento_130_analisis_lucy_friends_noteb.py',
    'experimento_130_detalle3_direcciones_bitcoin.py',
    'experimento_131_arquitecto_clave15_oraculos.py',
    'experimento_131_shabef_ensamblaje_salphaseion.py',
    'experimento_132_hashthetext_firsthint_anstoo.py',
    'experimento_133_operacion_puente_genesis_163.py',
    'experimento_133_patron_sha256_soup_tokens.py',
    'experimento_134_shabef_firsthint_lastcmd_dbbi_salph.py',
    'experimento_135_cruz_127_dbbi.py',
    'experimento_135_line1_salph_inner.py',
    'experimento_135_ultimo_comando.py'
]:
    print_section(fn, ['cands =', 'candidates =', 'keys =', 'cands[', 'for '], ['def evp', 'def try_dec', 'def try_decrypt', 'oracles =', 'for form in'])
