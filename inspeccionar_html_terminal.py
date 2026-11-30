with open('puzzles/gsmg_5btc/gsmg_home.html', 'r', encoding='utf-8') as f:
    html = f.read()

import re
pos = 0
while True:
    pos = html.find('terminal__line', pos)
    if pos == -1: break
    print('Found at', pos)
    print(html[pos-50:pos+150])
    print('='*40)
    pos += 14
