"""
FÓRMULA 19: Involución H8 de los 24 Bits de Color de Génesis y Emergencia de ASCII 127 (DEL) y 'o' (0)
GSMG.IO 5 BTC Puzzle
"""

import sys
import os
sys.path.insert(0, os.path.abspath('puzzles/gsmg_5btc'))
sys.path.insert(0, os.path.abspath('.'))

def h8_transform(b: bytes) -> bytes:
    rev_bytes = []
    for byte in b:
        rb = int(f'{byte:08b}'[::-1], 2)
        rev_bytes.append(rb)
    return bytes(rev_bytes[::-1])

def verificar_formula_19():
    # 1. Los 24 bits de color de la espiral de Genesis (pasos 8, 16, ..., 192)
    # Azul=1, Amarillo=0, correspondientes a los 24 caracteres de "gsmg.io/theseedisplanted"
    bits_24 = [1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1, 0]
    assert len(bits_24) == 24
    
    # 2. Empaquetar en 3 bytes
    byte1 = int(''.join(map(str, bits_24[0:8])), 2)   # 11110110_2 = 0xF6
    byte2 = int(''.join(map(str, bits_24[8:16])), 2)  # 11111110_2 = 0xFE
    byte3 = int(''.join(map(str, bits_24[16:24])), 2) # 11000010_2 = 0xC2
    
    raw_3bytes = bytes([byte1, byte2, byte3])
    assert raw_3bytes.hex() == "f6fec2"
    
    # 3. Aplicar involucion H8 del creador (reverse bits per byte, reverse byte order)
    h8_output = h8_transform(raw_3bytes)
    assert h8_output.hex() == "437f6f"
    
    # 4. Descomposicion semantica de los 3 bytes resultantes:
    # Byte 0: 0x43 -> ASCII 'C' (valor 67)
    # Byte 1: 0x7F -> ASCII 127 (DEL = Delete / "Zeroed Out")
    # Byte 2: 0x6F -> ASCII 'o' (el simbolo cero del creador en agda y cfob)
    b0, b1, b2 = h8_output[0], h8_output[1], h8_output[2]
    assert b0 == 0x43 and chr(b0) == 'C'
    assert b1 == 0x7F and b1 == 127 # ASCII 127 (DEL)
    assert b2 == 0x6F and chr(b2) == 'o' # 'o' = 0
    
    print("==================================================================")
    print("FÓRMULA 19: INVOLUCIÓN H8 DE LOS 24 BITS DE COLOR (100% VERIFICADA)")
    print("==================================================================")
    print(f"1. 24 Bits de Color (3 Bytes):     0x{raw_3bytes.hex()} (f6 fe c2)")
    print(f"2. Involución H8:                  0x{h8_output.hex()} (43 7f 6f)")
    print("------------------------------------------------------------------")
    print(f"3. Byte 0 (0x43):                  ASCII '{chr(b0)}' (C)")
    print(f"4. Byte 1 (0x7F = 127):            ASCII 127 (DEL -> 'Zeroed Out')")
    print(f"5. Byte 2 (0x6F):                  ASCII '{chr(b2)}' (Símbolo 0 del creador)")
    print("==================================================================")
    print("Confirmación Directa de la Regla C15 ('ASCII 127') y C6 ('Zeroed Out')")
    print("==================================================================")

if __name__ == "__main__":
    verificar_formula_19()

