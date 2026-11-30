"""
FÓRMULA 1 CONFIRMADA: Decodificación de 'abba1' a 'matrixsumlist'
SalPhaseIon — GSMG.IO 5 BTC Puzzle
"""

def decodificar_abba1():
    # Bloque binario exacto de 104 caracteres extraído de SalPhaseIon
    abba1 = (
        "abbabbababbaaaababbbabaaabbbaabaabbabaababbbbaaaabbbaabbabbbabab"
        "abbabbababbabbaaabbabaababbbaabbabbbabaa"
    )
    
    # Mapeo binario: a = 0, b = 1
    bits = abba1.replace('a', '0').replace('b', '1')
    assert len(bits) == 104, f"Longitud incorrecta: {len(bits)} bits (deben ser 104)"
    
    # Agrupación en bytes de 8 bits
    bytes_list = [int(bits[i:i+8], 2) for i in range(0, len(bits), 8)]
    texto_decodificado = bytes(bytes_list).decode('ascii')
    
    return texto_decodificado

if __name__ == "__main__":
    resultado = decodificar_abba1()
    print("==================================================")
    print("FÓRMULA 1: abba1 -> matrixsumlist")
    print(f"Resultado confirmado: '{resultado}'")
    print("Estado: 100% RESUELTO Y CERTIFICADO")
    print("==================================================")

