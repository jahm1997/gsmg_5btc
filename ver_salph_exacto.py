path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\README.md"
lines = open(path, encoding='utf-8').read().splitlines()
line = lines[370]

parts = line.split('**')
print("Total parts:", len(parts))
for i, p in enumerate(parts):
    print(f"--- PART {i} (len {len(p.split())} tokens) ---")
    print(p.strip())

