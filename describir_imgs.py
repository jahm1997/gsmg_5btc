import os
from PIL import Image

repo = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc'
for i in [3, 4, 5, 6, 7, 8, 9, 12, 13]:
    for ext in ['.webp', '.jpeg']:
        fn = f'extracted_img_{i}{ext}'
        p = os.path.join(repo, fn)
        if os.path.exists(p):
            im = Image.open(p)
            # Sample colors or inspect
            print(f'{fn}: size={im.size}')

