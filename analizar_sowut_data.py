with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_sowut-data.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re, json
# Find messages with media or photos
matches = re.findall(r'\{[^{}]*"media"[^{}]*\}', txt)
print(f'Matches with media: {len(matches)}')
for m in matches[:10]:
    print(m)

# Find all occurrences of image or photo
photos = re.findall(r'photo_\d+[^"\']+', txt)
print(f'Photos: {len(photos)}', photos[:10])

# Search for keywords in messages
for kw in ['buddha', 'buda', 'gold', 'ingot', 'sycee', 'pencil', 'crayon', 'ridge', 'ketchum', 'circle', 'space']:
    found = [m.start() for m in re.finditer(kw, txt, re.IGNORECASE)]
    print(f'Keyword {kw}: {len(found)}')
    for pos in found[:3]:
        print('  ->', txt[max(0, pos-100):min(len(txt), pos+200)].replace('\n', ' '))

