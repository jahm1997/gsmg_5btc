import os

for root, dirs, files in os.walk(r'c:\PROYECTOS\jahm1997\curva eliptica'):
    for f in files:
        if 'original_article' in f or 'Trithemius' in f:
            print(os.path.join(root, f))

