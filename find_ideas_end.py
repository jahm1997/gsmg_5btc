with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

pos_ideas = 180293
# Encontrar el final del div de la columna ideas
# Debe haber un </div> que cierra esa columna y luego un </div> que cierra .wrap
pos_script = content.find('<script>')
print("pos_script:", pos_script)
print("Contenido entre pos_ideas y pos_script (ultimos 1000 chars):")
print(content[pos_script-1000:pos_script])

