import os, re

for root, dirs, files in os.walk('puzzles/gsmg_5btc'):
    for f in files:
        if f.endswith(('.txt', '.json', '.html', '.md', '.py', '.js')):
            p = os.path.join(root, f)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as fl:
                    txt = fl.read()
                    if 'yellowblueprimes' in txt:
                        for m in re.finditer(r'.{0,40}yellowblueprimes.{0,60}', txt):
                            line = m.group(0).replace('\n', ' ')
                            if 'attempt' in p.lower() or 'intel' in p.lower() or 'log' in p.lower() or 'walkthrough' in p.lower():
                                print(f"{f}: {line}")
                                break
            except Exception:
                pass

