import glob, os

for f in glob.glob(r'c:\PROYECTOS\jahm1997\**\*', recursive=True):
    if 'extracted_img' in f:
        print(f)

