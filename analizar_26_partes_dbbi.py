import json

with open('puzzles/gsmg_5btc/bloques_salphaseion.json') as f:
    dbbi = json.load(f)['dbbi']

parts = dbbi.split('b')
print(f"Total parts: {len(parts)} (Letras A-Z: 26)")
for i, p in enumerate(parts):
    letter = chr(ord('a') + i)
    print(f"  {letter} ({i+1:2d}) [len={len(p)}]: '{p}'")

