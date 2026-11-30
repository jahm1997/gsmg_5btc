import os

for root, dirs, files in os.walk('puzzles/gsmg_5btc'):
    for f in files:
        if 'salph' in f.lower() or 'soup' in f.lower():
            print(os.path.join(root, f))

