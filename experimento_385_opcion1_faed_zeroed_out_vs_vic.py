# experimento_385_opcion1_faed_zeroed_out_vs_vic.py
import sys
import os

FAED_RAW = (
    "faedhgeggidbghfgehgfbfceecfbchccghbhfheefefgfehgegchihhhffgcihhhfgbgdffgcibefhgigdfhieegbf"
    "cihcdcehecdhgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecb"
    "faeffbceecfbfgfhgeihhhffgceehbaffbcihhhfgbgdffgcibefhgigdfhieegbfcihcdcehecdhgbhbhfhehgebdf"
    "haffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbceecfbfgfhgeihhhffgc"
    "cihgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbcee"
    "cfbfgfhgehgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfa"
    "effbceecfbfgfhgeihhbgcichhhfgbgdffgcibefh"
)

print(f"Longitud de faed: {len(FAED_RAW)}")

# Analicemos subcadenas repetidas en faed:
# Observemos si faed tiene repeticiones exactas de bloques largos!
seen = {}
for length in [50, 60, 70, 80, 90, 100, 110, 120]:
    for i in range(len(FAED_RAW) - length + 1):
        sub = FAED_RAW[i:i+length]
        if sub in FAED_RAW[i+1:]:
            pos2 = FAED_RAW.index(sub, i+1)
            print(f"Repeticion de longitud {length}: pos {i} y pos {pos2}")
            break

