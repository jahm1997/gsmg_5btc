import glob

for f in glob.glob('puzzles/gsmg_5btc/**/*.py') + glob.glob('puzzles/gsmg_5btc/**/*.md'):
    try:
        t = open(f, encoding='utf-8', errors='ignore').read()
        if 'help us build' in t.lower():
            print("FOUND:", f)
            idx = t.lower().find('help us build')
            print(t[max(0, idx-100):idx+300])
            break
    except Exception:
        pass

