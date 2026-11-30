with open("c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/MAPA_GSMG.html", "r", encoding="utf-8") as f:
    text = f.read()

needle = '4 · yinyang'
pos = text.find(needle)
if pos != -1:
    print(f"Encontrado 4 · yinyang en pos {pos}")
    print(text[pos-100:pos+600])

