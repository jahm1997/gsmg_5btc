import json
from collections import Counter
import random
import math
import time

d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
faed = d['faed']

markers = ('g', 'i')
tokens = []
i = 0
while i < len(faed):
    ch = faed[i]
    if ch not in markers:
        tokens.append(ch)
        i += 1
    else:
        tokens.append(faed[i:i+2])
        i += 2

unique_tokens = sorted(list(set(tokens)))
assert len(unique_tokens) == 25
print(f"Tokens únicos ({len(unique_tokens)}): {unique_tokens}")

# 25 alphabet letters (I and J merged as 'I', or 25 letters)
# A B C D E F G H I K L M N O P Q R S T U V W X Y Z (without J)
ALPHABET_25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"

# Let's test the VIC alphabet from Phase 3.2:
# In Phase 3.2: "FUBCDORA.LETHINGKYMVPS.JQZXW" -> strip '.', 26 letters -> drop J -> 25 letters:
vic_phrase = "FUBCDORALETHINGKYMVPSJQZXW"
vic_25 = "".join([c for c in vic_phrase if c != 'J'])
if len(vic_25) == 25:
    print(f"VIC 25 Alphabet: {vic_25}")
    mapping_vic = {tok: vic_25[idx] for idx, tok in enumerate(unique_tokens)}
    pt_vic = "".join([mapping_vic[t] for t in tokens])
    print(f"\nTexto con alfabeto VIC directo (primeros 120 caracteres):\n{pt_vic[:120]}")

# English letter frequencies:
# E T A O I N S H R D L C U M W F G Y P B V K J X Q Z
freq_eng = "ETAOINSHRDLCUMWFGYPBVKXQZ"
c = Counter(tokens)
sorted_tokens_by_freq = [tok for tok, cnt in c.most_common()]

mapping_freq = {tok: freq_eng[idx] for idx, tok in enumerate(sorted_tokens_by_freq)}
pt_freq = "".join([mapping_freq[t] for t in tokens])
print(f"\nTexto con orden de frecuencias directo (primeros 120 caracteres):\n{pt_freq[:120]}")

# Let's search for keywords in pt_freq or test hill-climbing
# Common words: THE, AND, FOR, ARE, BUT, NOT, YOU, ALL, ANY, CAN, HAD, HER, WAS, ONE, OUR, OUT, DAY, GET, HAS, HIM, HIS, HOW, MAN, NEW, NOW, OLD, SEE, TWO, WAY, WHO, BOY, DID, ITS, LET, PUT, SAY, SHE, TOO, USE
print("\nTokens count:", len(tokens))

