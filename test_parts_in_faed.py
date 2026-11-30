import json
bloques = json.load(open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json'))
dbbi = bloques['dbbi']
faed = bloques['faed']

parts = [p for p in dbbi.split('b') if len(p) > 0]
print(f'Total non-empty parts of dbbi: {len(parts)}')

found = {}
for p in set(parts):
    cnt = faed.count(p)
    found[p] = cnt

print('Occurrences in faed:')
for p, cnt in sorted(found.items(), key=lambda x: -x[1]):
    print(f'  "{p}": {cnt} times')

