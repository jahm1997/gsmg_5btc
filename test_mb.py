with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

pos_ideas = 180293
pos_mb = html.find('<div id="mb">')
chunk = html[pos_mb-200:pos_mb+50]
print("Chunk alrededor de pos_mb:")
print(repr(chunk))

