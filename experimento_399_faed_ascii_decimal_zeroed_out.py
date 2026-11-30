# experimento_399_faed_ascii_decimal_zeroed_out.py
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

P_98 = "hgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbceecfbfgfhge"

def to_digits_str(s):
    return "".join(str(ord(c) - ord('a') + 1) for c in s)

digits_faed = to_digits_str(FAED_RAW)
digits_p98 = to_digits_str(P_98)

print(f"FAED en digitos 1..9 (len {len(digits_faed)}):")
print(digits_faed[:100])
print(f"\nP_98 en digitos 1..9 (len {len(digits_p98)}):")
print(digits_p98)

# Construir tabla de mapeo de letras a..z con ceros removidos
table_zeroed = {}
for code in range(97, 123):
    ch = chr(code)
    s = str(code).replace('0', '')
    if s not in table_zeroed:
        table_zeroed[s] = []
    table_zeroed[s].append(ch)

# Tambien incluir mayusculas (65..90):
# 65..69, 70 ('7'), 71..79, 80 ('8'), 81..89, 90 ('9')
for code in range(65, 91):
    ch = chr(code)
    s = str(code).replace('0', '')
    if s not in table_zeroed:
        table_zeroed[s] = []
    table_zeroed[s].append(ch)

# Espacio (32 -> "32")
table_zeroed["32"] = [" "]

print("\nTabla de digitos sin ceros (longitudes de prefijo):")
for k in sorted(table_zeroed.keys(), key=lambda x: (len(x), x)):
    print(f"  '{k}' -> {table_zeroed[k]}")

# DFS con poda para segmentar digits_p98
def parse_segmentation(d_str, max_solutions=10):
    solutions = []
    memo = {}
    
    def dfs(idx, path):
        if len(solutions) >= max_solutions:
            return
        if idx == len(d_str):
            solutions.append("".join(path))
            return
        state = idx
        if state in memo and memo[state] >= 5:
            return
            
        for l in [1, 2, 3]:
            if idx + l <= len(d_str):
                prefix = d_str[idx:idx+l]
                if prefix in table_zeroed:
                    for ch in table_zeroed[prefix]:
                        dfs(idx + l, path + [ch])
                        if len(solutions) >= max_solutions:
                            return
        memo[state] = memo.get(state, 0) + 1

    dfs(0, [])
    return solutions

sol_p98 = parse_segmentation(digits_p98, 10)
print(f"\nResultados de segmentacion en P_98 ({len(sol_p98)} encontrados):")
for s in sol_p98[:5]:
    print(f"  {s}")

# Probemos tambien sobre el inicio de faed
sol_faed = parse_segmentation(digits_faed[:60], 10)
print(f"\nResultados de segmentacion en inicio de faed ({len(sol_faed)} encontrados):")
for s in sol_faed[:5]:
    print(f"  {s}")

