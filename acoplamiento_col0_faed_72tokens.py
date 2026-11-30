import json
import base64
import hashlib
from Crypto.Cipher import AES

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

# Tokenizar col0 y faed con escapes ('g', 'i')
def tokenize_vic(s, esc1='g', esc2='i'):
    toks = []
    i = 0
    while i < len(s):
        if s[i] in (esc1, esc2):
            if i + 1 < len(s):
                toks.append(s[i:i+2])
                i += 2
            else:
                toks.append(s[i])
                i += 1
        else:
            toks.append(s[i])
            i += 1
    return toks

toks_col0 = tokenize_vic(col0, 'g', 'i')
toks_faed = tokenize_vic(faed, 'g', 'i')

print("Tokens de Col0 (72 tokens):")
print(" ".join(toks_col0))

# Top-row de faed ('a':I, 'b':T, 'c':A, 'd':N, 'e':E, 'f':O, 'h':S)
top_map = {'a':'I', 'b':'T', 'c':'A', 'd':'N', 'e':'E', 'f':'O', 'h':'S'}
print("\nCol0 (72 tokens) con Top-Row ESTONIA aplicado:")
print("".join(top_map.get(t, f"[{t}]") for t in toks_col0))

# Que pasa si restamos/sumamos faed y dbbi o faed y col0 en Base 9 (mod 9)?
faed_nums = [ord(c) - ord('a') for c in faed]
dbbi_nums = [ord(c) - ord('a') for c in dbbi]
col0_nums = [ord(c) - ord('a') for c in col0]

# Repetir dbbi y col0 sobre los 570 chars de faed
faed_minus_dbbi = "".join(chr(ord('a') + (faed_nums[i] - dbbi_nums[i % 91]) % 9) for i in range(570))
faed_plus_dbbi  = "".join(chr(ord('a') + (faed_nums[i] + dbbi_nums[i % 91]) % 9) for i in range(570))
faed_minus_col0 = "".join(chr(ord('a') + (faed_nums[i] - col0_nums[i % 91]) % 9) for i in range(570))
faed_plus_col0  = "".join(chr(ord('a') + (faed_nums[i] + col0_nums[i % 91]) % 9) for i in range(570))

from collections import Counter
for name, s in [("faed - dbbi mod 9", faed_minus_dbbi),
                ("faed + dbbi mod 9", faed_plus_dbbi),
                ("faed - col0 mod 9", faed_minus_col0),
                ("faed + col0 mod 9", faed_plus_col0)]:
    toks = tokenize_vic(s, 'g', 'i')
    c = Counter(toks)
    ic = sum(v*(v-1) for v in c.values()) / (len(toks)*(len(toks)-1))
    print(f"{name:20s}: {len(toks)} tokens, IC={ic:.5f}, muestra={s[:30]}...")

# Y que pasa si convertimos Col0 (91 digitos en 1..9) como BigInt decimal igual que agda y cfob?
col0_dec_1_9 = int("".join(str(ord(c) - ord('a') + 1) for c in col0))
col0_dec_0_8 = int("".join(str(ord(c) - ord('a')) for c in col0))
col0_base9   = int("".join(str(ord(c) - ord('a')) for c in col0), 9)
dbbi_base9   = int("".join(str(ord(c) - ord('a')) for c in dbbi), 9)
faed_base9   = int("".join(str(ord(c) - ord('a')) for c in faed), 9)

print("\nConversiones BigInt (estilo agda/cfob):")
for label, val in [("col0_dec_1_9", col0_dec_1_9), ("col0_dec_0_8", col0_dec_0_8), ("col0_base9", col0_base9), ("dbbi_base9", dbbi_base9)]:
    hx = hex(val)[2:]
    if len(hx) % 2 == 1: hx = '0' + hx
    raw_b = bytes.fromhex(hx)
    printable = "".join(chr(b) if 32 <= b <= 126 else '.' for b in raw_b)
    print(f"  {label:14s}: {len(raw_b):2d} bytes | hex={hx[:32]}... | ascii={printable}")

