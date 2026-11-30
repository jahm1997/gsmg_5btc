with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html", "r", encoding="utf-8") as f:
    text = f.read()

idx1 = text.find("SALPHASEION · los 6 bloques")
idx2 = text.find("EL MENSAJE MAESTRO · log 8446")
print("=== SECCION SALPHASEION A LA RECETA ===")
print(text[idx1:idx2+500])

idx3 = text.find("Exp 383")
print("\n=== SECCION FINAL DE CARDS DE EXPERIMENTOS ===")
print(text[idx3:])

