# experimento_398_faed_con_vic_fase32.py
import sys

# P_98 raw
P_98 = "hgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbceecfbfgfhge"

# Los digitos 1..9 de P_98
digits_p98 = [ord(c) - ord('a') + 1 for c in P_98]

# El tablero VIC de Fase 3.2 usaba straddles 1 y 4 (segun "One for one, four for one"):
# "A fubcd-king & oracle-queen, thingky mvps, on a sad board"
# FUBCDORA. LETHINGKY MVPS.JQZXW
# Probemos las distintas configuraciones del tablero VIC de Fase 3.2 sobre los digitos de P_98:

row0_str = "FUBCDORA"  # 8 letras para los 8 digitos que no son straddle
row1_str = "LETHINGKY" # 9 letras para el primer straddle
row2_str = "MVPSJQZXW" # 9 letras para el segundo straddle

# Si los straddles son 1 y 4:
def decode_vic(digits, s1, s2, r0, r1, r2):
    res = []
    i = 0
    non_straddles = [d for d in range(1, 10) if d not in (s1, s2)]
    d_to_r0 = {d: r0[idx] for idx, d in enumerate(non_straddles) if idx < len(r0)}
    d_to_r1 = {d: r1[idx] for idx, d in enumerate(range(1, 10)) if idx < len(r1)}
    d_to_r2 = {d: r2[idx] for idx, d in enumerate(range(1, 10)) if idx < len(r2)}
    
    while i < len(digits):
        d = digits[i]
        if d == s1:
            if i + 1 < len(digits):
                res.append(d_to_r1.get(digits[i+1], '?'))
                i += 2
            else:
                break
        elif d == s2:
            if i + 1 < len(digits):
                res.append(d_to_r2.get(digits[i+1], '?'))
                i += 2
            else:
                break
        else:
            res.append(d_to_r0.get(d, '?'))
            i += 1
    return "".join(res)

print("Decodificaciones de P_98 con distintos pares de straddles:")
for s1 in range(1, 10):
    for s2 in range(s1 + 1, 10):
        # Solo pares donde se pueda decodificar sin errores
        dec = decode_vic(digits_p98, s1, s2, row0_str, row1_str, row2_str)
        # Calculemos que tan cercano a palabras en ingles es:
        # Palabras comunes: THE, AND, FOR, KEY, YOU, MATRIX, CHOICE, YIN, YANG
        upper = dec.upper()
        hits = [w for w in ["THE", "AND", "FOR", "KEY", "YOU", "YIN", "YANG", "PASS", "HALF"] if w in upper]
        if hits or (s1, s2) in [(1, 4), (7, 9)]:
            print(f"Straddles ({s1}, {s2}): {len(dec)} chars | Hits={hits} | Text: {dec[:50]}...")

