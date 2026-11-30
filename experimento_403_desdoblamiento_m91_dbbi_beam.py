# experimento_403_desdoblamiento_m91_dbbi_beam.py
import sys

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

assert len(M91) == 91
assert len(dbbi) == 91

AZ = "abcdefghijklmnopqrstuvwxyz"

print(f"M91 len: {len(M91)}")
print(f"dbbi len: {len(dbbi)}")

def get_candidates(formula_type, dbbi_base=0):
    cand_matrix = []
    for k in range(91):
        m_val = ord(M91[k].upper()) - ord('A')
        d_val = (ord(dbbi[k].lower()) - ord('a')) + dbbi_base
        
        if formula_type == "dbbi_minus_M":
            base_val = (d_val - m_val) % 26
        elif formula_type == "dbbi_plus_M":
            base_val = (d_val + m_val) % 26
        elif formula_type == "M_minus_dbbi":
            base_val = (m_val - d_val) % 26
            
        cands = [AZ[(base_val + shift) % 26] for shift in [0, 9, 18]]
        cand_matrix.append(cands)
    return cand_matrix

cands_F1_b0 = get_candidates("dbbi_minus_M", 0)

print("\nPosiciones 21..27 en F1 (dbbi - M91 mod 26, 'a'=0):")
for pos in range(21, 28):
    print(f"Pos {pos:2d} (M91={M91[pos]}, dbbi={dbbi[pos]}): {cands_F1_b0[pos]}")

# Verificamos que pos 21..26 contiene 'y', 'o', 'u', 'w', 'o', 'n' (o en que rango exacto cae):
for pos in range(20, 28):
    c0 = cands_F1_b0[pos][0]
    c1 = cands_F1_b0[pos][1]
    c2 = cands_F1_b0[pos][2]
    print(f"Pos {pos:2d} ({M91[pos]}): {c0} / {c1} / {c2}")

# Ahora veamos el puente completo pos 27..71:
print("\n--- CANDIDATOS POSICIONALES EN EL PUENTE (pos 27..71) ---")
for pos in range(27, 72):
    m_char = M91[pos]
    d_char = dbbi[pos]
    c_list = cands_F1_b0[pos]
    print(f"Pos {pos:2d} [M={m_char}, d={d_char}]: {c_list[0]} / {c_list[1]} / {c_list[2]}")
