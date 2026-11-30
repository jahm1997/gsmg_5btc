path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\README.md"
lines = open(path, encoding='utf-8').read().splitlines()
line = lines[370]

parts = line.split('**')
print("Total parts split by **:", len(parts))
for i, p in enumerate(parts):
    tokens = p.strip().split()
    print(f"Part {i}: len tokens={len(tokens)}, sample={' '.join(tokens[:15])}...{' '.join(tokens[-5:])}")

