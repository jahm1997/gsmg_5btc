with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect the DOM hierarchy of #mb:
# Trace all unclosed divs in text[:idx_mb]
idx_mb = text.find('id="mb"')
chunk = text[:idx_mb]

pos = 0
stack = []
while True:
    next_open = chunk.find('<div', pos)
    next_close = chunk.find('</div', pos)
    if next_open == -1 and next_close == -1:
        break
    if next_open != -1 and (next_close == -1 or next_open < next_close):
        # get tag snippet
        end_tag = chunk.find('>', next_open)
        tag_snip = chunk[next_open:end_tag+1]
        stack.append((next_open, tag_snip))
        pos = next_open + 4
    else:
        if stack:
            stack.pop()
        pos = next_close + 5

print('Unclosed divs before #mb:')
for p, snip in stack:
    print(' ', snip[:100])

