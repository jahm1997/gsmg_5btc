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
upper_mod4 = [coord for coord in upper_coords if (coord[0] - coord[1]) % 4 == 3]

assert len(lower_mod4) == 21
assert len(upper_mod4) == 28

yin_21_chars = "".join(dbbi_map[coord] for coord in lower_mod4)
yang_28_chars = "".join(m91_map[coord] for coord in upper_mod4)

print(f"Yin 21 chars ((r-c) % 4 == 3 in Lower):")
print(f"  {yin_21_chars}")

print(f"\nYang 28 chars ((r-c) % 4 == 3 in Upper):")
print(f"  {yang_28_chars}")
