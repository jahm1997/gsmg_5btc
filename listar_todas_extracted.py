import os
from PIL import Image

repo = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc'
for i in range(14):
    for ext in ['.png', '.webp', '.jpeg']:
        fn = f'extracted_img_{i}{ext}'
        p = os.path.join(repo, fn)
        if os.path.exists(p):
            im = Image.open(p)
            print(f'{fn}: size={im.size}, mode={im.mode}')

