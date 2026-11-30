with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect the entire chunk from <div id="modal-ideas" to <div id="mb">
idx2 = text.find('id="modal-ideas"')
idx_mb = text.find('<div id="mb">')
chunk2 = text[idx2:idx_mb]

pos = 0
stack2 = []
while True:
    next_open = chunk2.find('<div', pos)
    next_close = chunk2.find('</div', pos)
    if next_open == -1 and next_close == -1:
        break
    if next_open != -1 and (next_close == -1 or next_open < next_close):
        end_tag = chunk2.find('>', next_open)
        stack2.append((next_open, chunk2[next_open:end_tag+1]))
        pos = next_open + 4
    else:
        if stack2:
            stack2.pop()
        pos = next_close + 5

print('Unclosed divs in modal-ideas before #mb:')
for p, snip in stack2:
    print(' ', snip[:100])

