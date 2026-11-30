with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect the end of modal-ideas before #mb
idx_mb = text.find('<div id="mb">')
print('Snippet before <div id="mb">:')
print(repr(text[idx_mb-150:idx_mb]))

# Also check z-index of #mb:
# #mb has z-index: 50.
# .modal-full has z-index: 9999.
# We should give #mb z-index: 10000 so when a card is clicked, #mb is always on top!

