"""
FÓRMULA 3 CONFIRMADA: Decodificación de 'cfob' a 'thispassword'
SalPhaseIon — GSMG.IO 5 BTC Puzzle
"""

def decodificar_cfob():
    # Bloque exacto certificado de 29 caracteres de SalPhaseIon
    cfob = "cfobfdhgdobdgooiigdocdaoofidh"
    assert len(cfob) == 29, f"Longitud incorrecta: {len(cfob)}"
    
    # 1. Mapeo a dígitos: a..i -> 1..9, o -> 0
    map_digs = {'o': '0'}
    for i in range(1, 10):
        map_digs[chr(ord('a') + i - 1)] = str(i)
        
    digitos = "".join(map_digs[c] for c in cfob)
    assert len(digitos) == 29, f"Longitud de dígitos incorrecta: {len(digitos)}"
    
    # 2. Conversión de entero en Base 10 a Hexadecimal
    numero_decimal = int(digitos)
    hex_str = hex(numero_decimal)[2:]
    if len(hex_str) % 2 != 0:
        hex_str = "0" + hex_str
        
    # 3. Conversión de Hexadecimal a ASCII
    texto_decodificado = bytes.fromhex(hex_str).decode('ascii')
    assert texto_decodificado == "thispassword"
    
    return digitos, hex_str, texto_decodificado

if __name__ == "__main__":
    digs, h, resultado = decodificar_cfob()
    print("==================================================")
    print("FÓRMULA 3: cfob -> thispassword")
    print(f"Decimal (29d): {digs}")
    print(f"Hex:           {h}")
    print(f"Texto ASCII:   '{resultado}'")
    print("Estado: 100% RESUELTO Y CERTIFICADO")
    print("==================================================")
