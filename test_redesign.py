import re

html_path = 'puzzles/gsmg_5btc/MAPA_GSMG.html'
with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Localizar la columna izquierda (HERRAMIENTAS USADAS)
pos_herramientas = html.find('<div class="col">\n<h2>HERRAMIENTAS USADAS</h2>')
if pos_herramientas == -1:
    pos_herramientas = html.find('<h2>HERRAMIENTAS USADAS</h2>')
    pos_herramientas = html.rfind('<div class="col"', 0, pos_herramientas)

pos_graph = html.find('<div class="col" id="graph">')
herramientas_content = html[pos_herramientas:pos_graph].strip()
# Quitar el div envoltorio inicial y el final para aislar el contenido interno
# o conservarlo completo
print(f"Herramientas: {pos_herramientas} a {pos_graph}")

# 2. Localizar la columna derecha (IDEAS)
pos_ideas = html.find('<div class="col">\n<h2>IDEAS — <span class="star">★</span> son tuyas</h2>')
if pos_ideas == -1:
    pos_ideas = html.find('<h2>IDEAS — <span class="star">★</span> son tuyas</h2>')
    pos_ideas = html.rfind('<div class="col"', 0, pos_ideas)

# El final de la columna derecha llega antes del cierre de .wrap
# Busquemos los cierres antes de <div id="mb">
pos_mb = html.find('<div id="mb">')
# Justo antes de pos_mb hay cierres de div: </div>\n</div>\n</div>\n</div>...
# La columna ideas termina antes del cierre de .wrap
print(f"Ideas: {pos_ideas} a {pos_mb}")

# Validar que encontramos todo
assert pos_herramientas != -1 and pos_graph != -1 and pos_ideas != -1 and pos_mb != -1
print("Localización exitosa!")

