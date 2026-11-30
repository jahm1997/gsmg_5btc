"""
FÓRMULA 4 CONFIRMADA: Decodificación del bloque binario incrustado a 'enter'
SalPhaseIon — GSMG.IO 5 BTC Puzzle
"""

def decodificar_enter():
    # Bloque binario exacto incrustado en el blob AES de SalPhaseIon
    bin_enter = "abbaabababbabbbaabbbabaaabbaabababbbaaba"
    assert len(bin_enter) == 40, f"Longitud incorrecta: {len(bin_enter)}"
    
    # Extraer los 40 bits de solo a y b (a=0, b=1)
    bits = bin_enter.replace('a', '0').replace('b', '1')
    bytes_list = [int(bits[i:i+8], 2) for i in range(0, len(bits), 8)]
    texto_decodificado = bytes(bytes_list).decode('ascii')
    assert texto_decodificado == "enter"
    
    return texto_decodificado

if __name__ == "__main__":
    resultado = decodificar_enter()
    print("==================================================")
    print("FÓRMULA 4: bloque binario incrustado -> enter")
    print(f"Texto ASCII:   '{resultado}'")
    print("Estado: 100% RESUELTO Y CERTIFICADO")
    print("==================================================")
