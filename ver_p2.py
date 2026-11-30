path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\README.md"
lines = open(path, encoding='utf-8').read().splitlines()
line = lines[370]

parts = line.split('**')
tokens_p2 = parts[2].strip().split()
print("tokens in part 2:", len(tokens_p2))
print("unique tokens in part 2:", sorted(set(tokens_p2)))
print("first 30:", tokens_p2[:30])

