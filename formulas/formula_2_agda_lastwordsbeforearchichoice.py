"""
FÓRMULA 2 CONFIRMADA: Decodificación de 'agda' a 'lastwordsbeforearchichoice'
SalPhaseIon — GSMG.IO 5 BTC Puzzle
"""

def decodificar_agda():
    # Bloque exacto certificado de 63 caracteres de SalPhaseIon
    agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
    assert len(agda) == 63, f"Longitud incorrecta: {len(agda)}"
    
    # 1. Mapeo a dígitos decimales: a..i -> 1..9, o -> 0
    map_digs = {'o': '0'}
    for i in range(1, 10):
        map_digs[chr(ord('a') + i - 1)] = str(i)
        
    digitos = "".join(map_digs[c] for c in agda)
    assert len(digitos) == 63, f"Longitud de dígitos incorrecta: {len(digitos)}"
    
    # 2. Conversión de entero en Base 10 a Hexadecimal
    numero_decimal = int(digitos)
    hex_str = hex(numero_decimal)[2:]
    if len(hex_str) % 2 != 0:
        hex_str = "0" + hex_str
        
    # 3. Conversión de Hexadecimal a ASCII
    texto_decodificado = bytes.fromhex(hex_str).decode('ascii')
    assert texto_decodificado == "lastwordsbeforearchichoice"
    
    return digitos, hex_str, texto_decodificado

if __name__ == "__main__":
    digs, h, resultado = decodificar_agda()
    print("==================================================")
    print("FÓRMULA 2: agda -> lastwordsbeforearchichoice")
    print(f"Decimal (63d): {digs}")
    print(f"Hex:           {h}")
    print(f"Texto ASCII:   '{resultado}'")
    print("Estado: 100% RESUELTO Y CERTIFICADO")
    print("==================================================")
