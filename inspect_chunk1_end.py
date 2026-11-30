with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx1 = text.find('id="modal-herramientas"')
idx2 = text.find('id="modal-ideas"')
chunk1 = text[idx1:idx2]

print('Around position 30097 of chunk1:')
print(repr(chunk1[30050:30110]))

