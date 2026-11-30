# experimento_411_coordenadas_vic_reales.py
import sys

# El tablero VIC de Fase 3.2
# Straddles son 1 y 4 (según "One for one, four for one")
# Fila 0 (dígitos que no son straddle): 0, 2, 3, 5, 6, 7, 8, 9 (8 dígitos)
# Las 8 letras de Fila 0 son: F, U, B, C, D, O, R, A
# Fila 1 (straddle 1): 10..19 (10 letras)
# Las letras de Fila 1 son: . L E T H I N G K Y
# Fila 4 (straddle 4): 40..49 (10 letras)
# Las letras de Fila 4 son: M V P S . J Q Z X W

# Pero en faed los dígitos van de 1 a 9 (no hay 0).
# Y en faed los escapes son 7 y 9 (107 'g' y 75 'i').
# ¿Qué letras corresponden a cada celda si la cuadrícula es de 9 columnas (1..9)?
# Columna:  1  2  3  4  5  6  7  8  9
# Fila 0:   F  U  B  C  D  O [esc] R [esc]  (con 7 y 9 como escapes) -> F, U, B, C, D, O, _, R, _
# Fila 7:   A  .  L  E  T  H  I   N  G
# Fila 9:   K  Y  M  V  P  S  .   J  Q

# O con el alfabeto completo:
# Letras: F U B C D O R A L E T H I N G K Y M V P S J Q Z X W
print("Analisis de mapeos de coordenadas del tablero VIC...")

P_98 = "hgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbceecfbfgfhge"

def to_digits(s):
    return [ord(c) - ord('a') + 1 for c in s]

def tokenize_vic(digits, esc1=7, esc2=9):
    tokens = []
    i = 0
    while i < len(digits):
        d = digits[i]
        if d in (esc1, esc2):
            if i + 1 < len(digits):
                tokens.append((d, digits[i+1]))
                i += 2
            else:
                tokens.append((d, None))
                i += 1
        else:
            tokens.append((d,))
            i += 1
    return tokens

tokens = tokenize_vic(to_digits(P_98))
distinct = sorted(list(set(tokens)))

print(f"Total tokens en P_98: {len(tokens)}")
print(f"Simbolos distintos presentes ({len(distinct)}):")
for s in distinct:
    print(f"  {s}")

# Probemos poblar la cuadricula de 9 columnas con la clave FUBCDORA...:
# Si fila 0 usa digitos 1, 2, 3, 4, 5, 6, 8 (7 columnas):
# Fila 0: F U B C D O R (o FUBCDORA sin un espacio)
# Fila 7: L E T H I N G K Y
# Fila 9: M V P S J Q Z X W

grid_test = {
    (1,): 'F',
    (2,): 'U',
    (3,): 'B',
    (4,): 'C',
    (5,): 'D',
    (6,): 'O',
    (8,): 'R',
    # Prefijo 7:
    (7, 1): 'A',
    (7, 2): 'L',
    (7, 3): 'E',
    (7, 4): 'T',
    (7, 5): 'H',
    (7, 6): 'I',
    (7, 7): 'N',
    (7, 8): 'G',
    (7, 9): 'K',
    # Prefijo 9:
    (9, 1): 'Y',
    (9, 2): 'M',
    (9, 3): 'V',
    (9, 4): 'P',
    (9, 5): 'S',
    (9, 6): 'J',
    (9, 7): 'Q',
    (9, 8): 'Z',
    (9, 9): 'W'
}

txt_grid = "".join(grid_test.get(t, '?') for t in tokens)
print(f"\nTexto con cuadricula natural VIC (len {len(txt_grid)}):")
print(txt_grid)

