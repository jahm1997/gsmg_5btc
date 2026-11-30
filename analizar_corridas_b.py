import json
import re

with open('puzzles/gsmg_5btc/bloques_salphaseion.json') as f:
    dbbi = json.load(f)['dbbi']

matches = [m.start() for m in re.finditer(r'b+', dbbi)]
print(f"Total 'b's in dbbi: {dbbi.count('b')}")
for pos in matches:
    run = re.match(r'b+', dbbi[pos:]).group(0)
    print(f"Pos {pos:2d}: run of {len(run)} 'b's ('{run}')")

