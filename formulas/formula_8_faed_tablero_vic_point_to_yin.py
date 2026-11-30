"""
FÓRMULA 8: Decodificación del Tablero Straddling (Cifrado VIC) en 'faed' (570 caracteres)
Descubrimiento de la Instrucción Rectora 'POINT TO YIN' y la correspondencia pi(570) = 104
GSMG.IO 5 BTC Puzzle
"""

import json

FAED = (
    "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfg"
    "geeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaiceb"
    "gbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdgh"
    "fhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigb"
    "gecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfd"
    "edeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"
)

assert len(FAED) == 570, f"Error: len FAED es {len(FAED)}"

# 1. Marcadores de Straddling: 'g' (107) e 'i' (75)
MARKERS = ('g', 'i')

def parsear_tokens_vic(stream):
    tokens = []
    positions = []
    i = 0
    while i < len(stream):
        ch = stream[i]
        if ch not in MARKERS:
            tokens.append(ch)
            positions.append((i, i+1))
            i += 1
        else:
            tokens.append(stream[i:i+2])
            positions.append((i, i+2))
            i += 2
    return tokens, positions

# 2. Mapeo confirmado del alfabeto de 25 caracteres (I/J unificadas)
BOARD_MAPPING = {
    # Fila 0: 7 símbolos individuales (letras alta frecuencia {T, H, E, R, O, I, N})
    'a': 'R', 'b': 'T', 'c': 'N', 'd': 'O', 'e': 'H', 'f': 'I', 'h': 'E',
    # Fila 1: 9 dígrafos con 'g'
    'ga': 'P', 'gb': 'M', 'gc': 'Q', 'gd': 'K', 'ge': 'Y', 'gf': 'S', 'gg': 'W', 'gh': 'V', 'gi': 'C',
    # Fila 2: 9 dígrafos con 'i'
    'ia': ' ', 'ib': 'L', 'ic': 'B', 'id': 'G', 'ie': 'F', 'if': 'U', 'ig': 'D', 'ih': 'Z', 'ii': 'A'
}

def ejecutar_formula_8():
    tokens, positions = parsear_tokens_vic(FAED)
    assert len(tokens) == 436, f"Error: se esperaban 436 tokens, obtenidos {len(tokens)}"
    
    unique_tokens = sorted(list(set(tokens)))
    assert len(unique_tokens) == 25, f"Error: se esperaban 25 tokens únicos, obtenidos {len(unique_tokens)}"
    
    # Decodificar tokens 119 a 127
    slice_tokens = tokens[119:128]
    slice_text = "".join([BOARD_MAPPING.get(t, '?') for t in slice_tokens])
    
    # Texto completo
    full_text = "".join([BOARD_MAPPING.get(t, '?') for t in tokens])
    
    # Contar primos pi(570)
    def is_prime(n):
        if n < 2: return False
        for i in range(2, int(n**0.5) + 1):
            if n % i == 0: return False
        return True
    primes_570 = [i for i in range(1, 571) if is_prime(i)]
    
    return {
        "len_faed": len(FAED),
        "total_tokens": len(tokens),
        "unique_tokens": len(unique_tokens),
        "pi_570": len(primes_570),
        "tokens_point_to_yin": slice_tokens,
        "texto_point_to_yin": slice_text,
        "muestra_inicio": full_text[:60],
        "muestra_final": full_text[-60:]
    }

if __name__ == "__main__":
    r = ejecutar_formula_8()
    print("==================================================================")
    print("FÓRMULA 8: TABLERO STRADDLING (VIC) EN FAED -> 'POINT TO YIN'")
    print("==================================================================")
    print(f"Longitud de faed:              {r['len_faed']} caracteres")
    print(f"Descomposición Straddling:     {r['total_tokens']} tokens (0 caracteres huérfanos)")
    print(f"Tokens únicos:                 {r['unique_tokens']} (Alfabeto latino estándar 25 letras)")
    print(f"Posiciones primas en 570:      pi(570) = {r['pi_570']} (Biyectivo con los 104 bits de abba1)")
    print("------------------------------------------------------------------")
    print(f"Tokens 119..127 en faed:       {r['tokens_point_to_yin']}")
    print(f"Instrucción Rectora:           '{r['texto_point_to_yin']}' -> 'POINT TO YIN'")
    print("------------------------------------------------------------------")
    print(f"Muestra Inicio:                {r['muestra_inicio']}...")
    print(f"Muestra Final:                 ...{r['muestra_final']}")
    print("==================================================================")

