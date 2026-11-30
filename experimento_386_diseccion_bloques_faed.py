# experimento_386_diseccion_bloques_faed.py
import sys

FAED_RAW = (
    "faedhgeggidbghfgehgfbfceecfbchccghbhfheefefgfehgegchihhhffgcihhhfgbgdffgcibefhgigdfhieegbf"
    "cihcdcehecdhgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecb"
    "faeffbceecfbfgfhgeihhhffgceehbaffbcihhhfgbgdffgcibefhgigdfhieegbfcihcdcehecdhgbhbhfhehgebdf"
    "haffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbceecfbfgfhgeihhhffgc"
    "cihgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbcee"
    "cfbfgfhgehgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfa"
    "effbceecfbfgfhgeihhbgcichhhfgbgdffgcibefh"
)

# Busquemos los patrones que se repiten en faed
print("Longitud total:", len(FAED_RAW))

# Encontremos la repeticion maxima
max_len = 0
best_sub = ""
for l in range(10, 250):
    found = False
    for i in range(len(FAED_RAW) - l):
        sub = FAED_RAW[i:i+l]
        if FAED_RAW.count(sub) > 1:
            max_len = l
            best_sub = sub
            found = True
            break
    if not found:
        break

print(f"Subcadena repetida mas larga: longitud {max_len}")
print("Ocurrencias:")
start = 0
while True:
    idx = FAED_RAW.find(best_sub[:50], start)
    if idx == -1:
        break
    print(f"  Pos {idx}")
    start = idx + 1

# Segmentemos faed identificando los bloques que lo componen
# Veamos que bloque grande se repite:
print("\nBloque repetido (primeros 100 chars):")
print(best_sub[:100])

