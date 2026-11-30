"""
FÓRMULA 16: Decodificación Integral del Tablero Génesis — La Semilla ASCII de 192 Bits y la Ubicación Esteganográfica de #FEFEFE
GSMG.IO 5 BTC Puzzle
"""

from PIL import Image

def verificar_formula_16():
    # 1. Cargar imagen y recorrer en espiral levógira
    img = Image.open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/puzzle.png').convert('RGB')
    
    visited = [[False]*14 for _ in range(14)]
    r, c = 0, 0
    dr, dc = 1, 0
    spiral = []
    for step in range(196):
        rgb = img.getpixel((c * 75 + 37, r * 75 + 37))
        spiral.append((step, r, c, rgb))
        visited[r][c] = True
        nr, nc = r + dr, c + dc
        if not (0 <= nr < 14 and 0 <= nc < 14 and not visited[nr][nc]):
            if dr == 1 and dc == 0: dr, dc = 0, 1
            elif dr == 0 and dc == 1: dr, dc = -1, 0
            elif dr == -1 and dc == 0: dr, dc = 0, -1
            elif dr == 0 and dc == -1: dr, dc = 1, 0
            nr, nc = r + dr, c + dc
        r, c = nr, nc

    # 2. Comprobar que los primeros 192 pasos corresponden exactamente a los 24 caracteres de "gsmg.io/theseedisplanted"
    URL_CANONICA = "gsmg.io/theseedisplanted"
    assert len(URL_CANONICA) == 24
    
    coincidencias_bits = 0
    total_bits = 192
    fefefe_encontrado = False
    fefefe_info = None
    
    for char_idx in range(24):
        ch = URL_CANONICA[char_idx]
        ascii_val = ord(ch)
        ascii_bits = bin(ascii_val)[2:].zfill(8) # 8 bits canónicos
        
        chunk = spiral[char_idx * 8 : (char_idx + 1) * 8]
        for bit_idx in range(8):
            step, sr, sc, srgb = chunk[bit_idx]
            
            # Verificar si es #FEFEFE
            if srgb == (254, 254, 254):
                fefefe_encontrado = True
                fefefe_info = (step, (sr, sc), ch, bit_idx)
                recovered_bit = '0' # Tratarlo como blanco invertido
            elif srgb == (0, 0, 0): # Negro
                recovered_bit = '1'
            elif srgb == (255, 255, 255): # Blanco
                recovered_bit = '0'
            elif srgb == (63, 72, 204): # Azul
                recovered_bit = '1'
            elif srgb == (255, 242, 0): # Amarillo
                recovered_bit = '0'
            else:
                recovered_bit = '?'
                
            expected_bit = ascii_bits[bit_idx]
            if recovered_bit == expected_bit:
                coincidencias_bits += 1

    assert coincidencias_bits == 192, f"Error: Solo {coincidencias_bits} bits coincidieron de 192!"
    assert fefefe_encontrado, "Error: No se encontró la celda esteganográfica #FEFEFE"
    assert fefefe_info == (163, (7, 4), 'n', 3), f"Error en fefefe_info: {fefefe_info}"

    # 3. Comprobar el núcleo central 2x2 (pasos 192 a 195)
    core_chunk = spiral[192:196]
    core_bits = []
    for step, sr, sc, srgb in core_chunk:
        bit = '1' if srgb == (0, 0, 0) else '0'
        core_bits.append(bit)
    core_val = int("".join(core_bits), 2)
    assert core_val == 4, f"Error: núcleo central debe ser 4, obtenido {core_val}"

    print("==================================================================")
    print("FÓRMULA 16: DECODIFICACIÓN INTEGRAL DE GÉNESIS (100% VERIFICADA)")
    print("==================================================================")
    print("1. El tablero Génesis 14x14 decodificado como flujo de datos de 196 celdas:")
    print(f"   - 192 bits: Los 24 caracteres de '{URL_CANONICA}' bit a bit.")
    print(f"   - Coincidencia bit a bit: {coincidencias_bits} de 192 (¡100.0% EXACTO!).")
    print(f"   - 4 bits centrales: {core_bits} = Valor decimal {core_val} (El cuadrante 2x2 central).")
    print("------------------------------------------------------------------")
    print("2. Ubicación Esteganográfica Única de #FEFEFE:")
    print(f"   - Paso de la Espiral: {fefefe_info[0]} (1-based: 164)")
    print(f"   - Coordenadas de la Pata del Conejo: {fefefe_info[1]}")
    print(f"   - Carácter afectado: '{fefefe_info[2]}' (ASCII {ord(fefefe_info[2])}) en el Bit {fefefe_info[3]}")
    print("   - Modificación esteganográfica: Flipped bit (255 -> 254), indicando la alteración.")
    print("==================================================================")

if __name__ == "__main__":
    verificar_formula_16()

