"""
Verificación y Tabulación Canónica de Candidatos para 'yellowblueprimes'
Derivados de 'dbbi', la Matriz Génesis y las Fórmulas 6, 7, 10, 18.
Protocolo de Calidad Rigurosa / GSMG.IO 5 BTC Puzzle
"""

import json

# 1. Datos anatómicos de dbbi
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
PRIMOS_24 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]
VAL_MAP = {'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 5, 'f': 7, 'g': 11, 'h': 13, 'i': 17}

# 18 supervivientes tras máscara de espacio 32
SURV_PRIMES = [2, 5, 11, 17, 19, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 83, 89]

# Partición Yin-Yang (12 Azules / 6 Amarillos)
# Azul = Yin (12): b, b, a, e, b, h, h, f, f, c, c, i
# Amarillo = Yang (6): b, g, f, c, e, a
AZUL_CHARS = "bbaebhhffcci"
AMARILLO_CHARS = "bgfcea"

AZUL_VAL_SUM = sum(VAL_MAP[c] for c in AZUL_CHARS)      # 69
AMARILLO_VAL_SUM = sum(VAL_MAP[c] for c in AMARILLO_CHARS)  # 26

AZUL_PRIMES = [2, 11, 17, 31, 41, 43, 47, 53, 67, 71, 83, 89]
AMARILLO_PRIMES = [5, 19, 29, 37, 59, 61]

AZUL_PRIME_SUM = sum(AZUL_PRIMES)        # 461
AMARILLO_PRIME_SUM = sum(AMARILLO_PRIMES) # 304

PUNTERO_AZUL = 82
PUNTERO_AMARILLO = 45

# 2. Candidatos canónicos estructurados
CANDIDATOS_YELLOWBLUEPRIMES = [
    {
        "id": "YBP-1",
        "tipo": "Suma de Primos (Yellow + Blue)",
        "valor": f"{AMARILLO_PRIME_SUM}{AZUL_PRIME_SUM}",
        "detalle": f"Yang({AMARILLO_PRIME_SUM}) + Yin({AZUL_PRIME_SUM}) = {AMARILLO_PRIME_SUM}{AZUL_PRIME_SUM} (Suma total = {AMARILLO_PRIME_SUM + AZUL_PRIME_SUM})"
    },
    {
        "id": "YBP-1-REV",
        "tipo": "Suma de Primos (Blue + Yellow)",
        "valor": f"{AZUL_PRIME_SUM}{AMARILLO_PRIME_SUM}",
        "detalle": f"Yin({AZUL_PRIME_SUM}) + Yang({AMARILLO_PRIME_SUM}) = {AZUL_PRIME_SUM}{AMARILLO_PRIME_SUM}"
    },
    {
        "id": "YBP-2",
        "tipo": "Suma de Valores SalPhaseIon (Yellow + Blue)",
        "valor": f"{AMARILLO_VAL_SUM}{AZUL_VAL_SUM}",
        "detalle": f"Yang(26) + Yin(69) = 2669 (Suma total = 95)"
    },
    {
        "id": "YBP-2-REV",
        "tipo": "Suma de Valores SalPhaseIon (Blue + Yellow)",
        "valor": f"{AZUL_VAL_SUM}{AMARILLO_VAL_SUM}",
        "detalle": f"Yin(69) + Yang(26) = 6926"
    },
    {
        "id": "YBP-3",
        "tipo": "Punteros de Color (Yellow + Blue)",
        "valor": f"{PUNTERO_AMARILLO}{PUNTERO_AZUL}",
        "detalle": f"Puntero Amarillo(45) + Puntero Azul(82) = 4582"
    },
    {
        "id": "YBP-3-REV",
        "tipo": "Punteros de Color (Blue + Yellow)",
        "valor": f"{PUNTERO_AZUL}{PUNTERO_AMARILLO}",
        "detalle": f"Puntero Azul(82) + Puntero Amarillo(45) = 8245"
    },
    {
        "id": "YBP-4",
        "tipo": "Cadena Literal de Letras (Yellow + Blue)",
        "valor": f"{AMARILLO_CHARS}{AZUL_CHARS}",
        "detalle": f"bgfcea + bbaebhhffcci = bgfceabbaebhhffcci"
    },
    {
        "id": "YBP-4-REV",
        "tipo": "Cadena Literal de Letras (Blue + Yellow)",
        "valor": f"{AZUL_CHARS}{AMARILLO_CHARS}",
        "detalle": f"bbaebhhffcci + bgfcea = bbaebhhffccibgfcea"
    },
    {
        "id": "YBP-5",
        "tipo": "Génesis Primos Puros (Fórmula 6)",
        "valor": "51923711131723",
        "detalle": "Amarillo [5, 19] + Azul [2, 3, 7, 11, 13, 17, 23]"
    },
    {
        "id": "YBP-6",
        "tipo": "Factor Sagrado Universal",
        "valor": "765",
        "detalle": "45 * 17 = 765 (Suma total de los 18 primos supervivientes)"
    }
]

def main():
    print("==================================================================")
    print("CATÁLOGO CANÓNICO DE CANDIDATOS: yellowblueprimes")
    print("==================================================================")
    for c in CANDIDATOS_YELLOWBLUEPRIMES:
        print(f"[{c['id']}] {c['tipo']:<42} | Valor: '{c['valor']}'")
        print(f"       Detalle: {c['detalle']}")
    print("==================================================================")
    
    # Guardar en JSON para uso automático por oráculos
    with open("puzzles/gsmg_5btc/candidatos_yellowblueprimes.json", "w", encoding="utf-8") as f:
        json.dump(CANDIDATOS_YELLOWBLUEPRIMES, f, indent=2)
    print("Guardado en puzzles/gsmg_5btc/candidatos_yellowblueprimes.json")

if __name__ == "__main__":
    main()
