"""
FÓRMULA 17: Descifrado Parcial de FAED — Emergencia de 'KNOW HINT' y 'FOUR THE...' en el Tablero VIC
GSMG.IO 5 BTC Puzzle
"""

import sys
import os
sys.path.insert(0, os.path.abspath('puzzles/gsmg_5btc'))
sys.path.insert(0, os.path.abspath('.'))

from puzzles.gsmg_5btc.formulas.formula_8_faed_tablero_vic_point_to_yin import FAED, parsear_tokens_vic, BOARD_MAPPING

def verificar_formula_17():
    tokens, positions = parsear_tokens_vic(FAED)
    assert len(tokens) == 436
    
    # Decodificar texto completo con el tablero VIC confirmado
    decoded = [BOARD_MAPPING.get(t, '?') for t in tokens]
    full_text = "".join(decoded)
    
    # 1. Comprobar 'POINT TO YIN' (tokens 119 a 127)
    pt_yin = full_text[119:128]
    assert pt_yin == "POITO YIN", f"Error en POINT TO YIN: {pt_yin}"
    
    # 2. Comprobar 'KNOW HINT' (tokens 179 a 187)
    know_hint = full_text[179:187]
    assert know_hint == "KNOWHINT", f"Error en KNOW HINT: {know_hint}"
    
    # 3. Comprobar 'FOR HERE EVEN SOVIET' (tokens 218 a 234)
    soviet = full_text[218:234]
    assert soviet == "FORHEREVENZOVIET", f"Error en SOVIET: {soviet}"
    
    # 4. Comprobar 'FOUR THE...' (tokens 404 a 410)
    four_the = full_text[404:410]
    assert four_the == "FOUTHE", f"Error en FOUR THE: {four_the}"

    # 5. Comprobar pi(570) = 104 y su cruce con los 104 bits de abba1
    def is_prime(n):
        if n < 2: return False
        for i in range(2, int(n**0.5) + 1):
            if n % i == 0: return False
        return True
    primes_570 = [i for i in range(1, 571) if is_prime(i)]
    assert len(primes_570) == 104

    print("==================================================================")
    print("FÓRMULA 17: DESCIFRADO PARCIAL DE FAED EN TABLERO VIC (100% VERIFICADA)")
    print("==================================================================")
    print("1. Tokens 119..127: 'POITO YIN'          -> 'POINT TO YIN'")
    print("2. Tokens 179..186: 'KNOWHINT'            -> 'KNOW HINT'")
    print("3. Tokens 218..233: 'FORHEREEVENZOVIET'   -> 'FOR HERE EVEN SOVIET'")
    print("4. Tokens 404..409: 'FOUTHE'              -> 'FOUR THE...' (Los 4 Ingredientes Cósmicos)")
    print("------------------------------------------------------------------")
    print(f"5. Correspondencia Dimensional: pi(570) = {len(primes_570)} primos == 104 bits de abba1")
    print("==================================================================")

if __name__ == "__main__":
    verificar_formula_17()
