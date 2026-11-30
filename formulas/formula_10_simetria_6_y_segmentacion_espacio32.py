"""
FÓRMULA 10: La Segmentación Espacio 32 de DBBI en 6 Fragmentos y la Conservación de Discordantes
GSMG.IO 5 BTC Puzzle
"""

import json

def verificar_formula_10():
    # 1. 24 Primos de Génesis en DBBI
    PRIMOS_AZULES = [2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83] # 15
    PRIMOS_AMARILLOS = [11, 23, 29, 47, 61, 67, 73, 79, 89]                  # 9
    
    sum_azul = sum(PRIMOS_AZULES)
    sum_amarillo = sum(PRIMOS_AMARILLOS)
    diff_global = sum_azul - sum_amarillo
    
    assert sum_azul == 484, f"Error: sum_azul={sum_azul}"
    assert sum_amarillo == 479, f"Error: sum_amarillo={sum_amarillo}"
    assert diff_global == 5, f"Error: diff_global={diff_global}"
    
    # 2. Los 6 Discordantes
    # Mapeo canónico de SalPhaseIon: a=0, b=1, c=2, d=3, e=5, f=7, g=11, h=13, i=17
    MAP_VALS = {'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 5, 'f': 7, 'g': 11, 'h': 13, 'i': 17}
    
    # 3 Azules: bbg (b=1, b=1, g=11)
    disc_azul = ['b', 'b', 'g']
    sum_disc_azul = sum(MAP_VALS[c] for c in disc_azul)
    assert sum_disc_azul == 13, f"Error: sum_disc_azul={sum_disc_azul}" # Modulo sagrado 13!
    
    # 3 Amarillos: heb (h=13, e=5, b=1)
    disc_amarillo = ['h', 'e', 'b']
    sum_disc_amarillo = sum(MAP_VALS[c] for c in disc_amarillo)
    assert sum_disc_amarillo == 19, f"Error: sum_disc_amarillo={sum_disc_amarillo}"
    
    diff_disc = sum_disc_amarillo - sum_disc_azul
    assert diff_disc == 6, f"Error: diff_disc={diff_disc}" # Diferencia 6!
    
    sum_total_disc = sum_disc_azul + sum_disc_amarillo
    assert sum_total_disc == 32, f"Error: sum_total_disc={sum_total_disc}" # Espacio ASCII 32 ' '
    
    # 3. Cargar dbbi y aplicar segmentación por espacio 32
    d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
    dbbi = d['dbbi']
    PRIMOS_24 = sorted(PRIMOS_AZULES + PRIMOS_AMARILLOS)
    chars_24 = [dbbi[p-1] for p in PRIMOS_24]
    
    # Índices discordantes en la lista de 24 (0-based)
    discord_indices = [1, 3, 5, 8, 20, 21]
    
    text_spaces = list(chars_24)
    for i in discord_indices:
        text_spaces[i] = ' '
    str_spaces = "".join(text_spaces)
    
    fragmentos = [w for w in str_spaces.split(' ') if w]
    assert fragmentos == ['b', 'b', 'b', 'ae', 'gbhhfffccec', 'ia'], f"Error en fragmentos: {fragmentos}"
    
    longitudes = [len(f) for f in fragmentos]
    assert longitudes == [1, 1, 1, 2, 11, 2], f"Error en longitudes: {longitudes}"
    assert sum(longitudes) == 18, f"Error: total supervivientes debe ser 18, obtenido {sum(longitudes)}"

    print("==================================================")
    print("FÓRMULA 10: Segmentación Espacio 32 en 6 Fragmentos (100% VERIFICADA)")
    print(f"1. Primos: Azul={sum_azul}, Amarillo={sum_amarillo} (Total={sum_azul+sum_amarillo})")
    print(f"2. Discordantes: Azul={sum_disc_azul} (módulo sagrado 13), Amarillo={sum_disc_amarillo}")
    print(f"   Diferencia Discordantes (Amarillo - Azul): {sum_disc_amarillo} - {sum_disc_azul} = {diff_disc}")
    print(f"   Suma Discordantes: {sum_disc_azul} + {sum_disc_amarillo} = {sum_total_disc} (Espacio ASCII 32 ' ')")
    print(f"3. Segmentación en 6 Fragmentos:")
    for idx, f in enumerate(fragmentos):
        print(f"   Fragmento {idx+1}: '{f}' (len={len(f)})")
    print(f"   Bloque central (11 chars): '{fragmentos[4]}'")
    print("==================================================")

if __name__ == "__main__":
    verificar_formula_10()
