with open("c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/MAPA_GSMG.html", "r", encoding="utf-8") as f:
    text = f.read()

needle = 'id="ceros"'
pos = text.find(needle)
if pos != -1:
    print(f"Encontrado en pos {pos}")
    # Buscar el cierre del div
    # El div tiene class="law"
    end_pos = text.find('</div>', pos)
    # Puede tener divs anidados o tablas, busquemos hasta la siguiente seccion o siguiente <div class=
    next_div = text.find('<div class="', pos + 20)
    print(f"Longitud estimada: {next_div - pos}")
    print(text[pos:pos+500])
    print("...\nFinal:")
    print(text[next_div-200:next_div])

