import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    soup = json.load(f)
dbbi = soup["dbbi"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"

diff = "".join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi, M91))
tail_64 = diff[27:]

print(f"Index 21: dbbi='{dbbi[21]}', M91='{M91[21]}', diff='{diff[21]}'")
print(f"Offset 40 (index 67): dbbi='{dbbi[67]}', M91='{M91[67]}', diff='{diff[67]}', tail_64[40]='{tail_64[40]}'")
print(f"Offset 53 (index 80): dbbi='{dbbi[80]}', M91='{M91[80]}', diff='{diff[80]}', tail_64[53]='{tail_64[53]}'")
