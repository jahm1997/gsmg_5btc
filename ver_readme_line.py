path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\README.md"
lines = open(path, encoding='utf-8').read().splitlines()

for i, ln in enumerate(lines):
    if "d b b i" in ln or "dbbi" in ln:
        print(f"Line {i}:")
        print(ln[:300])
        print("...")
        print("Length of line:", len(ln))

