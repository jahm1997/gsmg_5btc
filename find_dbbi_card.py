with open('MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

import re
matches = [m.start() for m in re.finditer(r'card-dbbi|h-dbbi|id="dbbi"', html)]
print('Matches para id de dbbi:', len(matches))
for m in matches[:5]:
    print('Fragmento:', repr(html[m-20:m+120]))

