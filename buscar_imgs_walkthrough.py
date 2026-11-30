with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_assets_js_views_walkthrough.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
imgs = re.findall(r'assets/[^"\']+\.(?:webp|png|jpg|jpeg)', txt)
print(f'Images in walkthrough.js: {len(imgs)}')
for im in imgs[:30]:
    print(' ', im)

