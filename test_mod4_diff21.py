import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    soup = json.load(f)
dbbi = soup["dbbi"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"

lower_coords = [(r, c) for r in range(14) for c in range(14) if r > c]
upper_coords = [(r, c) for r in range(14) for c in range(14) if r < c]
dbbi_map = {coord: dbbi[i] for i, coord in enumerate(lower_coords)}
m91_map = {coord: M91[i] for i, coord in enumerate(upper_coords)}

lower_mod4 = [coord for coord in lower_coords if (coord[0] - coord[1]) % 4 == 3]

# Transposed pairing for the 21 Yin cells: (r, c) in Yin <-> (c, r) in Yang!
# Notice: if (r - c) % 4 == 3, then (c - r) % 4 == 1, so (c, r) is in Yang!
diff_trans_21 = []
for r, c in lower_mod4:
    ch_yin = dbbi_map[(r, c)]
    ch_yang = m91_map[(c, r)]
    d = (ord(ch_yin) - ord(ch_yang)) % 26
    diff_trans_21.append(chr(ord('a') + d))

s_diff_21 = "".join(diff_trans_21)
print(f"Diff trans 21 Yin cells: {s_diff_21}")
