import os, glob

files = glob.glob('puzzles/gsmg_5btc/*.js') + glob.glob('puzzles/gsmg_5btc/*.html') + glob.glob('puzzles/gsmg_5btc/*.md') + glob.glob('puzzles/gsmg_5btc/*.py')
terms = ['four by one', 'one by one', 'strategic', 'am i here', 'wake up', 'despierta', 'posicion', 'cuatro por uno', 'uno por uno', '1 by 1', '4 by 1', 'ciao bella', 'little bunny', 'bunny hunter']

for fpath in files:
    try:
        with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        for t in terms:
            if t.lower() in content.lower():
                print(f'Match "{t}" in {fpath}')
    except Exception as e:
        pass

