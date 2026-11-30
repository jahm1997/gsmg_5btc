# experimento_389_componentes_elementales_faed.py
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

# Definamos las piezas identificadas:
P_98 = "hgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbceecfbfgfhge"
Q_43 = "cihhhfgbgdffgcibefhgigdfhieegbfcihcdcehecd"

# Verifiquemos en que posiciones de FAED_RAW aparece Q_43:
p = 0
while True:
    idx = FAED_RAW.find(Q_43, p)
    if idx == -1:
        break
    print(f"Q_43 aparece en pos {idx}")
    p = idx + 1

# Veamos si hay prefijos comunes o como se descompone FAED_RAW entero en terminos de tokens:
# Reemplacemos temporalmente P_98 por [P] y Q_43 por [Q]:
repr_str = FAED_RAW.replace(P_98, "[P_98]\n").replace(Q_43, "[Q_43]\n")
print("\nEstructura macroscopica de FAED:")
print(repr_str)

