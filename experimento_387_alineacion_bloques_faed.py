# experimento_387_alineacion_bloques_faed.py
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

# Busquemos los bloques repetidos de longitud >= 20
min_len = 20
matches = []
i = 0
while i < len(FAED_RAW):
    best_len = 0
    best_target = -1
    for j in range(len(FAED_RAW)):
        if abs(i - j) < 10:
            continue
        l = 0
        while i + l < len(FAED_RAW) and j + l < len(FAED_RAW) and FAED_RAW[i+l] == FAED_RAW[j+l]:
            l += 1
        if l > best_len and l >= min_len:
            best_len = l
            best_target = j
    if best_len >= min_len:
        matches.append((i, best_target, best_len, FAED_RAW[i:i+best_len]))
        i += best_len
    else:
        i += 1

print(f"Total bloques encontrados repetidos: {len(matches)}")
for m in matches:
    print(f"Pos {m[0]:3d} matches Pos {m[1]:3d} (len {m[2]:3d}): {m[3][:40]}...")

# Ahora veamos el patron recurrente de faed:
# Hay una frase que se repite como un bucle / estribillo / mensaje repetido!
# Comparemos las distintas instancias de ese bloque que se repite!

