import glob, os

for f in glob.glob(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\**\*', recursive=True):
    if f.endswith(('.js', '.json', '.html', '.md', '.txt')):
        try:
            with open(f, 'r', encoding='utf-8', errors='ignore') as fp:
                t = fp.read()
            for name in ['extracted_img', 'img_4', 'img_7']:
                if name in t:
                    print(f'Match {name} in {f}')
        except:
            pass

