import json
d = json.load(open('puzzles/gsmg_5btc/bloques_salphaseion.json'))
faed = d['faed']

print("faed[150:170]:", faed[150:170])
print("faed[162] (1-based 163):", faed[162])
print("faed[163] (1-based 164):", faed[163])

