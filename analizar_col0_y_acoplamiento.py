import json
from collections import Counter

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

print("Col0 len:", len(col0))
print("Letras distintas en Col0:", sorted(list(set(col0))))
print("Frecuencias en Col0:", Counter(col0))

# Tokenizar Col0 igual que faed (escapes 'g'=7 e 'i'=9)
def tokenize_vic(s, esc1='g', esc2='i'):
    toks = []
    i = 0
    while i < len(s):
        if s[i] in (esc1, esc2):
            if i + 1 < len(s):
                toks.append(s[i:i+2])
                i += 2
            else:
                return toks, 1 # resto 1
        else:
            toks.append(s[i])
            i += 1
    return toks, 0

toks_col0, rem_col0 = tokenize_vic(col0, 'g', 'i')
print(f"\nTokenizacion VIC de Col0 con escapes ('g', 'i'): {len(toks_col0)} tokens, resto={rem_col0}")
counts = Counter(toks_col0)
N = len(toks_col0)
ic_col0 = sum(c*(c-1) for c in counts.values()) / (N*(N-1)) if N > 1 else 0
print(f"IC de Col0 tokenizado: {ic_col0:.5f}")

# Y que pasa si tokenizamos dbbi puro con todos los pares de escapes posibles?
print("\nTokenizacion de dbbi puro y de Col0 con todos los pares de escapes:")
for e1_idx in range(9):
    for e2_idx in range(e1_idx+1, 9):
        e1 = chr(ord('a') + e1_idx)
        e2 = chr(ord('a') + e2_idx)
        t_d, r_d = tokenize_vic(dbbi, e1, e2)
        t_c, r_c = tokenize_vic(col0, e1, e2)
        c_d = Counter(t_d)
        c_c = Counter(t_c)
        ic_d = sum(v*(v-1) for v in c_d.values()) / (len(t_d)*(len(t_d)-1))
        ic_c = sum(v*(v-1) for v in c_c.values()) / (len(t_c)*(len(t_c)-1))
        if (r_d == 0 and ic_d > 0.068) or (r_c == 0 and ic_c > 0.068):
            print(f"  Escapes ({e1},{e2}) -> dbbi: {len(t_d)} toks (r={r_d}, IC={ic_d:.5f}) | Col0: {len(t_c)} toks (r={r_c}, IC={ic_c:.5f})")

# Comprobar si alguna subcadena de Col0 aparece en faed o viceversa
print("\nSubcadenas de Col0 (>= 4 chars) que aparecen literalmente dentro de faed:")
for L in range(8, 3, -1):
    matches = []
    for i in range(len(col0) - L + 1):
        sub = col0[i:i+L]
        if sub in faed:
            matches.append((i, sub, faed.find(sub)))
    if matches:
        print(f"  Longitud {L}: {matches}")

