import glob

files = glob.glob('puzzles/gsmg_5btc/**/*.md', recursive=True) + glob.glob('puzzles/gsmg_5btc/**/*.txt', recursive=True) + glob.glob('puzzles/gsmg_5btc/**/*.py', recursive=True)

query = 'unbalanced equation'
found = []
for f in files:
    try:
        with open(f, 'r', encoding='utf-8', errors='ignore') as fp:
            c = fp.read()
            if query.lower() in c.lower():
                found.append(f)
    except: pass

print(f'Encontrado "{query}" en {len(found)} archivos:')
for f in found[:10]:
    print(' -', f)

