import json
with open('puzzles/gsmg_5btc/candidatos_yellowblueprimes.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
for d in data:
    print(f"{d['id']}: {d['nombre']} -> valor='{d['valor']}'")

