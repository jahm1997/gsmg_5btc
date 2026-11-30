import json
from collections import Counter

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi']
faed = bloques['faed']
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

def tokenize_vic(s, esc1='g', esc2='i'):
    toks = []
    i = 0
    while i < len(s):
        if s[i] in (esc1, esc2):
            if i + 1 < len(s):
                toks.append(s[i:i+2])
                i += 2
            else:
                return toks, 1
        else:
            toks.append(s[i])
            i += 1
    return toks, 0

opciones = []
for i in range(91):
    d = ord(dbbi[i]) - ord('a')
    m = ord(M91[i].lower()) - ord('a')
    opts = sorted(list({chr(ord('a') + (d + 9*k - m) % 26) for k in (0, 1, 2)}))
    opciones.append(opts)

col0 = "".join(o[0] for o in opciones)

faed_nums = [ord(c) - ord('a') for c in faed]
dbbi_nums = [ord(c) - ord('a') for c in dbbi]
col0_nums = [ord(c) - ord('a') for c in col0]

# Probar con todos los desplazamientos posibles (0..90) de dbbi y col0 sobre faed
print("Buscando desplazamientos o inversiones de dbbi/col0 sobre faed:")
for offset in range(91):
    s_plus_dbbi  = "".join(chr(ord('a') + (faed_nums[i] + dbbi_nums[(i + offset) % 91]) % 9) for i in range(570))
    s_minus_dbbi = "".join(chr(ord('a') + (faed_nums[i] - dbbi_nums[(i + offset) % 91]) % 9) for i in range(570))
    s_plus_col0  = "".join(chr(ord('a') + (faed_nums[i] + col0_nums[(i + offset) % 91]) % 9) for i in range(570))
    s_minus_col0 = "".join(chr(ord('a') + (faed_nums[i] - col0_nums[(i + offset) % 91]) % 9) for i in range(570))
    
    for label, s in [("faed+dbbi", s_plus_dbbi), ("faed-dbbi", s_minus_dbbi), ("faed+col0", s_plus_col0), ("faed-col0", s_minus_col0)]:
        toks, rem = tokenize_vic(s, 'g', 'i')
        if len(toks) in (479, 484) and offset == 0:
            print(f"  [OFFSET 0 EXACTO] {label:10s} -> len(toks) = {len(toks)} (Resto={rem})")

# Que pasa si evaluamos todas las 36 parejas de escapes sobre (faed + dbbi) y (faed + col0)?
s_479 = "".join(chr(ord('a') + (faed_nums[i] + dbbi_nums[i % 91]) % 9) for i in range(570))
s_484 = "".join(chr(ord('a') + (faed_nums[i] + col0_nums[i % 91]) % 9) for i in range(570))

print("\nParejas de escapes con resto=0 e IC estilo ingles (0.064..0.078) en s_479 y s_484:")
for e1_i in range(9):
    for e2_i in range(e1_i+1, 9):
        e1 = chr(ord('a') + e1_i)
        e2 = chr(ord('a') + e2_i)
        for name, s in [("s_479 (faed+dbbi)", s_479), ("s_484 (faed+col0)", s_484)]:
            t, r = tokenize_vic(s, e1, e2)
            if r == 0:
                c = Counter(t)
                ic = sum(v*(v-1) for v in c.values()) / (len(t)*(len(t)-1))
                if 0.063 <= ic <= 0.078:
                    print(f"  {name} | Escapes ({e1},{e2}): {len(t)} tokens, resto=0, IC={ic:.5f}")

