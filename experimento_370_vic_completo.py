#!/usr/bin/env python3
"""
Experimento 370 — Decodificación Completa de la Secuencia VIC de Fase 3.2 (Línea 06).

Línea 06:
15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112

Tablero VIC documentado:
Fila 0 (directa): F U B C D O R A (en columnas 0, 2, 3, 5, 6, 7, 8, 9) con escapes en 1 y 4.
Fila 1 (escape 1): L E T H I N G K Y M
Fila 2 (escape 4): V P S . J Q Z X W (o variantes)
"""

digits = "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112"
print(f"Longitud de la secuencia de dígitos: {len(digits)}")

# Construir tablero VIC
# Columnas: 0..9
# Escapes: 1 y 4
# Fila 0: 0->F, 2->U, 3->B, 5->C, 6->D, 7->O, 8->R, 9->A
# Fila 1: 10->L, 11->E, 12->T, 13->H, 14->I, 15->N, 16->G, 17->K, 18->Y, 19->M
# Fila 2: 40->V, 41->P, 42->S, 43->., 44->J, 45->Q, 46->Z, 47->X, 48->W (o variantes)

vic_map = {
    '0': 'F', '2': 'U', '3': 'B', '5': 'C', '6': 'D', '7': 'O', '8': 'R', '9': 'A',
    '10': 'L', '11': 'E', '12': 'T', '13': 'H', '14': 'I', '15': 'N', '16': 'G', '17': 'K', '18': 'Y', '19': 'M',
    '40': 'V', '41': 'P', '42': 'S', '43': '.', '44': 'J', '45': 'Q', '46': 'Z', '47': 'X', '48': 'W', '49': ' '
}

# Decodificar
i = 0
decoded = []
while i < len(digits):
    if digits[i] in ('1', '4'):
        code = digits[i:i+2]
        decoded.append(vic_map.get(code, f'[{code}]'))
        i += 2
    else:
        code = digits[i]
        decoded.append(vic_map.get(code, f'[{code}]'))
        i += 1

full_vic = "".join(decoded)
print("\nTexto decodificado completo:")
print(full_vic)
print(f"\nLongitud total de caracteres decodificados: {len(full_vic)}")

# Comparar con M91
m91_expected = "INCASEYOUMANAGETOCRACKTHISTHEFIRSTPARTOFTHECIPHERISSOVASYOUTHINKITISANDITISNOTSOJUSTKEEPON"
print(f"\n¿Empieza por M91?: {full_vic.startswith(m91_expected)}")
if full_vic.startswith(m91_expected):
    tail = full_vic[len(m91_expected):]
    print(f"\n🔥🔥🔥 ¡¡¡COLA POSTERIOR A M91 ({len(tail)} caracteres)!!! 🔥🔥🔥")
    print(f"Tail: '{tail}'")

