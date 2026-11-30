with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\sowut.html', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
imgs = re.findall(r'src=["\']([^"\']+)["\']', txt)
print('Images in sowut.html:', imgs)

# Also check index_walkthrough.html
with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\index_walkthrough.html', 'r', encoding='utf-8', errors='ignore') as f:
    txt_walk = f.read()
imgs_walk = re.findall(r'src=["\']([^"\']+)["\']', txt_walk)
print('Images in index_walkthrough.html:', len(imgs_walk), imgs_walk[:20])

