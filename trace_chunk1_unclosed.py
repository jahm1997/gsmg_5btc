with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect modal-herramientas unclosed divs:
idx1 = text.find('id="modal-herramientas"')
idx2 = text.find('id="modal-ideas"')

chunk1 = text[idx1:idx2]
pos = 0
stack1 = []
while True:
    next_open = chunk1.find('<div', pos)
    next_close = chunk1.find('</div', pos)
    if next_open == -1 and next_close == -1:
        break
    if next_open != -1 and (next_close == -1 or next_open < next_close):
        end_tag = chunk1.find('>', next_open)
        stack1.append((next_open, chunk1[next_open:end_tag+1]))
        pos = next_open + 4
    else:
        if stack1:
            stack1.pop()
        pos = next_close + 5

print('Unclosed divs inside modal-herramientas before modal-ideas:')
for p, snip in stack1:
    print(' ', snip[:100])

