with open('MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

idx = html.find('id="faed"')
print('idx faed:', idx)
print(html[idx:idx+1500])

