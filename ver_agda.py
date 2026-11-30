path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\README.md"
lines = open(path, encoding='utf-8').read().splitlines()
line = lines[370]

parts = line.split('**')
agda_raw = parts[4].strip()
agda_tokens = agda_raw.split()
print("agda token count:", len(agda_tokens))
print("agda tokens:", agda_tokens)
print("agda text:", ''.join(agda_tokens))

# What is agda? In the puzzle, lastwordsbeforearchichoice:
# In H8: "lastwordsbeforearchichoice"

