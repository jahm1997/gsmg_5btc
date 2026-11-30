path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\README.md"
lines = open(path, encoding='utf-8').read().splitlines()
line = lines[370]

parts = line.split('**')
tokens_p0 = parts[0].strip().lstrip('>').strip().split()
print("tokens in part 0:", len(tokens_p0))
print("unique tokens in part 0:", sorted(set(tokens_p0)))
print("tokens:", tokens_p0)

