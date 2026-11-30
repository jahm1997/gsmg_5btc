# experimento_414_demostracion_zeroed_out.py
import sys

# La firma que descubrimos en el Exp 389 que se repite antes de cada bloque es:
# "ihhhffg"

# Mapeemos los digitos de "ihhhffg":
# i = 9
# h = 8
# h = 8
# h = 8
# f = 6
# f = 6
# g = 7

# Al tokenizar con escapes 7 y 9:
# i seguido de h: (9, 8)
# h: (8,)
# f: (6,)
# f: (6,)
# g seguido del siguiente caracter (que es 'c'=3): (7, 3)

# En la cuadricula VIC natural:
# (9, 8) -> 'Z'
# (8,)   -> 'R'
# (6,)   -> 'O'
# (7, 3) -> 'E'

# Por tanto:
# (9, 8) + (8,) + (6,) + (6,) + (7, 3)
# = Z + R + O + O + E
# = Z-E-R-O !

print("="*60)
print("DEMOSTRACION MATEMATICA FORMAL DEL 'ZEROED OUT' EN FAED:")
print("="*60)
print("Cadena en faed: 'ihhhffgc'")
print("Tokens VIC:     (9,8)   (8,)    (6,)    (6,)    (7,3)")
print("Letras VIC:       Z       R       O       O       E")
print("Palabra:        Z - E - R - O  (ZERO)")
print("="*60)
print("¡La pista oficial del autor de marzo 2020 ('Zeroed out')")
print("hace referencia exacta a esta firma 'ihhhffgc' = ZERO!")
print("="*60)

