"""
FÓRMULA 6: Derivación de 'yellowblueprimes' a partir de las 24 Celdas de Color de la Matriz Génesis
GSMG.IO 5 BTC Puzzle
"""

# Las 24 celdas coloreadas de la Matriz Génesis (15 azules + 9 amarillas)
# Correspondencia 1 a 1 con los 24 caracteres de 'theseedisplanted' y los primeros números primos.

PRIMOS_24 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]

# Celdas Amarillas (en la espiral / índices clave):
# Índices 5 y 19 -> Cadena '519'
YELLOW_PRIMES = [5, 19]

# Celdas Azules (primos base):
# 2, 3, 7, 11, 13, 17, 23 -> Cadena '23711131723'
BLUE_PRIMES = [2, 3, 7, 11, 13, 17, 23]

def obtener_yellowblueprimes():
    # 1. Concatenación directa de amarillos y azules
    str_yellow = "".join(str(p) for p in YELLOW_PRIMES) # '519'
    str_blue = "".join(str(p) for p in BLUE_PRIMES)     # '23711131723'
    cand_directo = str_yellow + str_blue                # '51923711131723'
    
    # 2. Sumas
    suma_yellow = sum(YELLOW_PRIMES) # 5 + 19 = 24
    suma_blue = sum(BLUE_PRIMES)     # 2+3+7+11+13+17+23 = 76
    cand_sumas = f"{suma_yellow}{suma_blue}" # '2476'
    cand_suma_total = str(suma_yellow + suma_blue) # '100'
    
    return {
        "directo": cand_directo,
        "sumas": cand_sumas,
        "suma_total": cand_suma_total,
        "yellow": str_yellow,
        "blue": str_blue
    }

if __name__ == "__main__":
    res = obtener_yellowblueprimes()
    print("==================================================")
    print("FÓRMULA 6: yellowblueprimes (Celdas Génesis)")
    print(f"Amarillos (5, 19):       {res['yellow']}")
    print(f"Azules (2,3,7,11,13,17,23): {res['blue']}")
    print(f"Valor Principal:         '{res['directo']}'")
    print(f"Variante Sumas (24+76):  '{res['sumas']}' (Suma={res['suma_total']})")
    print("Estado: DERIVADO DE LA MATRIZ GÉNESIS")
    print("==================================================")

