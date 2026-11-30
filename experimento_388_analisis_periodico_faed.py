# experimento_388_analisis_periodico_faed.py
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

pattern = "hgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbceecfbfgfhge"
print(f"Longitud del patron: {len(pattern)} caracteres")

idx = 0
positions = []
while True:
    p = FAED_RAW.find(pattern[:50], idx)
    if p == -1:
        break
    positions.append(p)
    idx = p + 1

print(f"Ocurrencias del patron ({len(positions)}):", positions)

# Imprimamos que hay entre cada ocurrencia
prev = 0
for i, p in enumerate(positions):
    print(f"\n--- SECCION {i} (chars {prev} a {p}, len {p - prev}) ---")
    print(FAED_RAW[prev:p])
    print(f"--- PATRON REPETIDO {i} (chars {p} a {p+len(pattern)}, len {len(pattern)}) ---")
    print(FAED_RAW[p:p+len(pattern)])
    prev = p + len(pattern)

print(f"\n--- COLA FINAL (chars {prev} a {len(FAED_RAW)}, len {len(FAED_RAW) - prev}) ---")
print(FAED_RAW[prev:])

