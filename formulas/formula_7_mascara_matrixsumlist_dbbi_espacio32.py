"""
FÓRMULA 7: Máscara 91-bit de 'matrixsumlist' sobre dbbi (24 Posiciones Primas)
Aislamiento del Espacio ASCII 32 y Conservación ASCII 127 (DEL)
GSMG.IO 5 BTC Puzzle
"""

PRIMOS_24 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]
GENESIS_COLORES_24 = "BBBBYBBBYYBBBBYBBYYBYYBY" # 15 Azul (B), 9 Amarillo (Y)

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

VAL_MAP = {
    'a': 0,
    'b': 1,
    'c': 2,
    'd': 3,
    'e': 5,
    'f': 7,
    'g': 11,
    'h': 13,
    'i': 17
}

def construir_mascara_matrixsumlist_91():
    """Convierte 'matrixsumlist' (13 bytes = 104 bits) a 91 bits retirando el bit 0 inicial de cada byte."""
    palabra = "matrixsumlist"
    bits_91 = ""
    for c in palabra:
        b = bin(ord(c))[2:].zfill(8)
        bits_91 += b[1:] # 7 bits ASCII
    return bits_91

def ejecutar_formula_7():
    m91 = construir_mascara_matrixsumlist_91()
    assert len(m91) == 91, f"Error: len m91 es {len(m91)}"
    assert len(DBBI) == 91, f"Error: len DBBI es {len(DBBI)}"
    
    # 24 caracteres en posiciones primas
    chars_24 = [DBBI[p - 1] for p in PRIMOS_24]
    
    # Bits de la máscara en las 24 posiciones primas
    mask_primes = [m91[p - 1] for p in PRIMOS_24]
    
    # Desfase natural 35 mod 24 = 11 (35 ceros en la máscara de 91 bits = C(7,3))
    shift = 35 % 24 # 11
    shifted_mask = [mask_primes[(i + shift) % 24] for i in range(24)]
    
    discordantes = []
    supervivientes = []
    
    for i in range(24):
        ch = chars_24[i]
        val = VAL_MAP[ch]
        p = PRIMOS_24[i]
        col = GENESIS_COLORES_24[i]
        
        bit_col = '1' if col == 'B' else '0'
        bit_mascara = shifted_mask[i]
        
        if bit_col != bit_mascara:
            discordantes.append((i, p, col, ch, val))
        else:
            supervivientes.append((i, p, col, ch, val))
            
    suma_disc = sum(d[4] for d in discordantes)
    suma_super = sum(s[4] for s in supervivientes)
    suma_total = suma_disc + suma_super
    
    str_disc = "".join(d[3] for d in discordantes)
    str_super = "".join(s[3] for s in supervivientes)
    
    return {
        "len_dbbi": len(DBBI),
        "len_mascara": len(m91),
        "num_primos": len(PRIMOS_24),
        "discordantes": str_disc,
        "suma_discordantes": suma_disc,
        "supervivientes": str_super,
        "suma_supervivientes": suma_super,
        "suma_total": suma_total,
        "caracter_ascii_espacio": chr(suma_disc) if 32 <= suma_disc <= 126 else None,
        "es_ascii_del_127": (suma_total == 127)
    }

if __name__ == "__main__":
    r = ejecutar_formula_7()
    print("==================================================================")
    print("FÓRMULA 7: MÁSCARA MATRIXSUMLIST SOBRE DBBI Y 24 POSICIONES PRIMAS")
    print("==================================================================")
    print(f"Longitud de dbbi:              {r['len_dbbi']} caracteres")
    print(f"Longitud de máscara 13x7:      {r['len_mascara']} bits (56 unos, 35 ceros)")
    print(f"Posiciones primas en 91:       pi(91) = {r['num_primos']}")
    print("------------------------------------------------------------------")
    print(f"6 Caracteres Discordantes:     '{r['discordantes']}' (b, b, g, h, e, b)")
    print(f"Suma Numérica Discordantes:    {r['suma_discordantes']} -> ASCII '{r['caracter_ascii_espacio']}' (ESPACIO)")
    print("------------------------------------------------------------------")
    print(f"18 Caracteres Supervivientes:  '{r['supervivientes']}'")
    print(f"Suma Numérica Supervivientes:  {r['suma_supervivientes']} (Binario: 1011111 = 3er bloque de dbbi)")
    print("------------------------------------------------------------------")
    print(f"Conservación Total:            {r['suma_discordantes']} + {r['suma_supervivientes']} = {r['suma_total']} (ASCII 127 / DEL)")
    print(f"¿Verifica ASCII 127 (DEL)?:     {r['es_ascii_del_127']}")
    print("==================================================================")

