# -*- coding: utf-8 -*-
from pathlib import Path
base = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

scripts_136_145 = [
    'experimento_136_comandos_decentraland.py',
    'experimento_136_estimador.py',
    'experimento_136_withoutfurtherado_dbbi_salph.py',
    'experimento_137_chicuadrado.py',
    'experimento_137_dbbi_matrixsumlist_vigenere.py',
    'experimento_137_return_to_source_prime_basics.py',
    'experimento_138_base16.py',
    'experimento_138_coprimos_euler_phi91_dbbi.py',
    'experimento_138_personal_dutch_wortel_lucy.py',
    'experimento_139_bateria_dual_A_B.py',
    'experimento_139_conejo_diagonal_dbbi.py',
    'experimento_139_cribdrag.py',
    'experimento_140_desde_mejor.py',
    'experimento_140_matriz_7x13_dbbi_sumas.py',
    'experimento_140_sustitucion_monolexica_dbbi.py',
    'experimento_141_basin_hopping.py',
    'experimento_141_raw_key_iv_48bytes_dbbi.py',
    'experimento_142_rapido_nl.py',
    'experimento_142_sumas_palabras_dbbi_392_genesis.py',
    'experimento_143_conejo_compuestas_dbbi.py',
    'experimento_143_modelo_autor.py',
    'experimento_144_cribdrag_biyeccion.py',
    'experimento_144_permutaciones_sopa_completa.py',
    'experimento_144_polybius_faed_dbbi.py',
    'experimento_145_firsthint_lastcmd_xor_anstoo.py',
    'experimento_145_hint_plus_answers.py',
    'experimento_145_wordlist.py'
]

for s in scripts_136_145:
    p = base / s
    if p.exists():
        content = p.read_text(encoding='utf-8', errors='ignore')
        has_oracle = any(k in content for k in ['Cipher', 'evaluar_candidato', 'evp', 'try_decrypt', 'try_dec'])
        print(f"=== {s} ({len(content.splitlines())} lines) -> oracle: {has_oracle} ===")
        for line in content.splitlines():
            if any(k in line for k in ['cands =', 'candidates =', 'candidates.add', 'cands[', 'keys =']):
                print("  ", line.strip()[:100])
