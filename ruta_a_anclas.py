import json

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\bloques_salphaseion.json', 'r') as f:
    d = json.load(f)

faed = d['faed']
s = ''.join(str(ord(c) - ord('a') + 1) for c in faed)

tokens = []
i = 0
while i < len(s):
    if s[i] in ('7', '9'):
        tokens.append(s[i:i+2])
        i += 2
    else:
        tokens.append(s[i])
        i += 1

top_map = {
    '1': 'I', '2': 'T', '3': 'A', '4': 'N', '5': 'E', '6': 'O', '8': 'S'
}

anchors = ['YINGYANG', 'YINYANG', 'SALVATION', 'SOURCE']

def test_anchor(word):
    L = len(word)
    hits = []
    for pos in range(len(tokens) - L + 1):
        win = tokens[pos:pos+L]
        ok = True
        cand_map = dict(top_map)
        for t, ch in zip(win, word):
            if t in cand_map:
                if cand_map[t] != ch:
                    ok = False
                    break
            else:
                if ch in cand_map.values():
                    ok = False
                    break
                cand_map[t] = ch
        if ok:
            hits.append((pos, win, cand_map))
    return hits

print("=== RUTA A: TEST DE CONSISTENCIA DE ANCLAS EN FAED ===")
for anc in anchors:
    res = test_anchor(anc)
    print(f"Palabra obligatoria '{anc}': {len(res)} posiciones compatibles con ESTONIA top-row.")
    for pos, win, m in res[:5]:
        new_assignments = {k: v for k, v in m.items() if k not in top_map}
        print(f"   -> Pos {pos:3d}: tokens {win} | Asigna: {new_assignments}")

