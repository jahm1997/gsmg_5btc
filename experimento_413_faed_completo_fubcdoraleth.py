# experimento_413_faed_completo_fubcdoraleth.py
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

tokens_all = tokenize_vic(to_digits(FAED_RAW))
print(f"Total tokens en FAED completo: {len(tokens_all)}")

# Cuadricula VIC natural que dio 'FOR U FOUR':
grid_vic = {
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

txt_full = "".join(grid_vic.get(t, '?') for t in tokens_all)
print(f"\nTexto decodificado completo de FAED (len {len(txt_full)}):")
print(txt_full)

# Identificar las secciones del texto completo:
# Recordemos que P_98 se repetia 4 veces:
P_txt = "RLRURORDRHUCORFOOCORFOCZUHRBBHODFORUFOURDRNOROOBDORBCORODORHUBDRORDRRRDBUOFDOOUBDDBOUOIRH"
count_P = txt_full.count(P_txt)
print(f"\nOcurrencias exactas de P_txt en el texto completo: {count_P}")

# Veamos que hay ANTES de la primera repeticion de P_txt:
first_p = txt_full.find(P_txt)
print(f"\nPrefijo antes de P_txt (len {first_p}):")
print(txt_full[:first_p])

# Veamos que hay entre las repeticiones:
# Dividamos txt_full por P_txt:
parts = txt_full.split(P_txt)
print(f"\nTotal partes separadas por P_txt: {len(parts)}")
for i, part in enumerate(parts):
    print(f"Parte {i} (len {len(part)}): {part}")

