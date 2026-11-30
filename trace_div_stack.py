with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect chunk1: modal-herramientas
idx1 = text.find('id="modal-herramientas"')
idx2 = text.find('id="modal-ideas"')

chunk1 = text[idx1:idx2]
# Find each <div and </div in chunk1
pos = 0
stack = []
while True:
    next_open = chunk1.find('<div', pos)
    next_close = chunk1.find('</div', pos)
    if next_open == -1 and next_close == -1:
        break
    if next_open != -1 and (next_close == -1 or next_open < next_close):
        stack.append(next_open)
        pos = next_open + 4
    else:
        if stack:
            stack.pop()
        pos = next_close + 5

print('Unclosed divs in chunk1 at relative positions:', stack)
if stack:
    for p in stack:
        print('Unclosed div snippet:', repr(chunk1[p:p+60]))

