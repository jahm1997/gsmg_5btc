import os, time

repo = r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc'
for fname in sorted(os.listdir(repo)):
    if fname.startswith(('img_', 'extracted_img_')):
        p = os.path.join(repo, fname)
        st = os.stat(p)
        print(f'{fname}: created {time.ctime(st.st_ctime)}, modified {time.ctime(st.st_mtime)}, size={st.st_size}')

