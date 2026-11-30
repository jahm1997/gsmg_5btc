with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect CSS for #mb vs .modal-full:
idx_css = text.find('#mb{')
print('CSS of #mb:')
print(text[idx_css:idx_css+300])

idx_mf = text.find('.modal-full{')
print('\nCSS of .modal-full:')
print(text[idx_mf:idx_mf+300])

