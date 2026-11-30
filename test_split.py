import sys

html_path = 'puzzles/gsmg_5btc/MAPA_GSMG.html'
with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Herramientas
pos_herramientas = 5711
pos_graph = 8020
herramientas_raw = html[pos_herramientas:pos_graph]
# Extraer solo el contenido interior de <div class="col">...</div>
# Viene como: <div class="col">\n<h2>HERRAMIENTAS USADAS</h2>...</div>\n\n
assert herramientas_raw.startswith('<div class="col">')
assert herramientas_raw.endswith('</div>\n\n') or herramientas_raw.endswith('</div>\n') or herramientas_raw.endswith('</div>')
# Quitar el div externo
inner_herramientas = herramientas_raw[len('<div class="col">'):].rstrip()
if inner_herramientas.endswith('</div>'):
    inner_herramientas = inner_herramientas[:-6]

# 2. Ideas
pos_ideas = 180293
pos_mb = html.find('<div id="mb">')
# Busquemos donde cierra la columna ideas
# En chunk vimos: </p>\n</div>\n</div>\n\n\n\n\n</div>\n</div>\n</div>\n\n<div id="mb">
# Los divs son:
# cierre de #exp354: </div>
# cierre de la columna ideas: </div>
# y luego quedan los cierres de .wrap etc
pos_ideas_content_end = html.rfind('</div>\n</div>\n\n\n\n\n</div>', pos_ideas, pos_mb)
if pos_ideas_content_end == -1:
    pos_ideas_content_end = html.rfind('</div>\n</div>', pos_ideas, pos_mb)

# Verifiquemos exactamente el bloque
ideas_raw = html[pos_ideas:pos_ideas_content_end+13]
print("ideas_raw starts:", ideas_raw[:60])
print("ideas_raw ends:", repr(ideas_raw[-60:]))

