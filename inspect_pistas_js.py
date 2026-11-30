with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("PISTAS")
print("idx:", idx)
print(text[idx:idx+3500])
