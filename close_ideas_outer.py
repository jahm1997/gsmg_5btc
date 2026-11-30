with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Add one more </div> before <div id="mb"> to close <div id="modal-ideas" class="modal-full">
idx_mb = text.find('<div id="mb">')
text = text[:idx_mb] + "</div>\n\n" + text[idx_mb:]

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Closed modal-ideas outer div perfectly!")

