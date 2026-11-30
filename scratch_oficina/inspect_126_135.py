# -*- coding: utf-8 -*-
from pathlib import Path
base = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

scripts_126_135 = [
    'experimento_126_conejo_fefefe_anatomia_salph.py',
    'experimento_126_mojibake_32.py',
    'experimento_126_tabla_dbbi_sobre_faed.py',
    'experimento_127_diagonal_iching_y_cosmic.py',
    'experimento_127_mojibake_sustitucion.py',
    'experimento_127_shabef_anstoo_cadena_canonica.py',
    'experimento_128_asalto_h8_point_to_yin_salph.py',
    'experimento_128_bloque_1539.py',
    'experimento_128_detalle1_postura_conejo.py',
    'experimento_129_detalle2_mirada_madriguera_primos.py',
    'experimento_129_ensamblaje_directo_cosmic.py',
    'experimento_129_romper_clave15.py',
    'experimento_130_analisis_lucy_friends_noteb.py',
    'experimento_130_calibrar_columnas.py',
    'experimento_130_detalle3_direcciones_bitcoin.py',
    'experimento_131_15_incognitas.py',
    'experimento_131_arquitecto_clave15_oraculos.py',
    'experimento_131_shabef_ensamblaje_salphaseion.py',
    'experimento_132_deconstruccion_shabef_anstoo.py',
    'experimento_132_hashthetext_firsthint_anstoo.py',
    'experimento_132_vigenere_15.py',
    'experimento_133_diccionario.py',
    'experimento_133_operacion_puente_genesis_163.py',
    'experimento_133_patron_sha256_soup_tokens.py',
    'experimento_134_hash_sopa.py',
    'experimento_134_permutaciones_valores_reales.py',
    'experimento_134_shabef_firsthint_lastcmd_dbbi_salph.py',
    'experimento_135_cruz_127_dbbi.py',
    'experimento_135_line1_salph_inner.py',
    'experimento_135_ultimo_comando.py'
]

for s in scripts_126_135:
    p = base / s
    if p.exists():
        content = p.read_text(encoding='utf-8', errors='ignore')
        has_oracle = any(k in content for k in ['Cipher', 'evaluar_candidato', 'evp', 'try_decrypt', 'try_dec'])
        print(f"=== {s} ({len(content.splitlines())} lines) -> oracle: {has_oracle} ===")
        for line in content.splitlines():
            if any(k in line for k in ['cands =', 'candidates =', 'candidates.add', 'cands[', 'keys =']):
                print("  ", line.strip()[:100])
