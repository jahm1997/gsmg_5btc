import json, os

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d = json.load(open(os.path.join(BASE_DIR, "bloques_salphaseion.json")))
dbbi = d["dbbi"]
faed = d["faed"]

print("dbbi len:", len(dbbi), "set:", sorted(set(dbbi)))
print("faed len:", len(faed), "set:", sorted(set(faed)))

# Let's count letter frequencies in dbbi and faed
from collections import Counter
print("dbbi freqs:", Counter(dbbi))
print("faed freqs:", Counter(faed))

