import json

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi']
faed = bloques['faed']
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

opciones = []
for i in range(91):
    d = ord(dbbi[i]) - ord('a')
    m = ord(M91[i].lower()) - ord('a')
    opts = sorted(list({chr(ord('a') + (d + 9*k - m) % 26) for k in (0, 1, 2)}))
    opciones.append(opts)

col0 = "".join(o[0] for o in opciones)
col1 = "".join(o[1] for o in opciones)
col2 = "".join(o[2] for o in opciones)

print("Columna 0 (menor de las 3 opciones, 91 chars):")
print(col0)
print("\nColumna 1 (media de las 3 opciones, 91 chars):")
print(col1)
print("\nColumna 2 (mayor de las 3 opciones, 91 chars):")
print(col2)

print("\nBuscando prefijos de los bloques de salphaseion ('abba', 'agda', 'cfob', 'dbbi', 'faed', 'fead') en opciones:")
for target in ['abba', 'agda', 'cfob', 'dbbi', 'faed', 'fead', 'fade', 'deaf', 'dead', 'feed', 'face', 'cafe', 'babe', 'beef', 'bead', 'seed', 'desk', 'quit', 'keys', 'half', 'live', 'long', 'fund', 'need', 'also', 'they', 'this', 'part', 'case']:
    for pos in range(91 - len(target) + 1):
        if all(target[j] in opciones[pos + j] for j in range(len(target))):
            shifts = []
            for j in range(len(target)):
                d = ord(dbbi[pos+j]) - ord('a')
                m = ord(M91[pos+j].lower()) - ord('a')
                for k in (0, 1, 2):
                    if chr(ord('a') + (d + 9*k - m) % 26) == target[j]:
                        shifts.append(k)
                        break
            print(f"  '{target:6s}' en pos {pos:2d}..{pos+len(target)-1:2d} | shifts k={shifts} | M91='{M91[pos:pos+len(target)]}' | dbbi='{dbbi[pos:pos+len(target)]}'")

