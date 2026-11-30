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
    'experimento_136_comandos_decentraland.py',
    'experimento_136_withoutfurtherado_dbbi_salph.py',
    'experimento_137_dbbi_matrixsumlist_vigenere.py',
    'experimento_137_return_to_source_prime_basics.py',
    'experimento_138_coprimos_euler_phi91_dbbi.py',
    'experimento_138_personal_dutch_wortel_lucy.py',
    'experimento_139_bateria_dual_A_B.py',
    'experimento_139_conejo_diagonal_dbbi.py',
    'experimento_140_matriz_7x13_dbbi_sumas.py',
    'experimento_140_sustitucion_monolexica_dbbi.py',
    'experimento_141_raw_key_iv_48bytes_dbbi.py',
    'experimento_142_sumas_palabras_dbbi_392_genesis.py',
    'experimento_143_conejo_compuestas_dbbi.py',
    'experimento_144_permutaciones_sopa_completa.py',
    'experimento_144_polybius_faed_dbbi.py',
    'experimento_145_firsthint_lastcmd_xor_anstoo.py',
    'experimento_145_hint_plus_answers.py',
    'experimento_145_wordlist.py'
]:
    print_section(fn, ['cands =', 'candidates =', 'keys =', 'cands[', 'for '], ['def evp', 'def try_dec', 'def try_decrypt', 'oracles =', 'for form in'])
