with open('MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

idx = html.find('id="dbbi"')
print('idx:', idx)
print(html[idx:idx+1200])

