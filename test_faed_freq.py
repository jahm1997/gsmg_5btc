import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    soup = json.load(f)
faed = soup["faed"]

distinct = sorted(list(set(faed)))
print("Distinct chars in faed:", distinct)
print("Count of distinct chars:", len(distinct))
