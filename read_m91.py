with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\experimento_367_alcanzabilidad_m91.py", "r", encoding="utf-8") as f:
    for line in f:
        if "M91" in line and "=" in line and len(line) > 50:
            print(line.strip())

