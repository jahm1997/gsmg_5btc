path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\README.md"
lines = open(path, encoding='utf-8').read().splitlines()

for i in range(365, min(len(lines), 410)):
    print(f"L{i}: {lines[i]}")

