import os, re

for root, dirs, files in os.walk('puzzles/gsmg_5btc'):
    for f in files:
        if f.endswith(('.py', '.md', '.txt', '.js')):
            p = os.path.join(root, f)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as fl:
                    txt = fl.read()
                    if 'intertwined' in txt.lower():
                        for m in re.finditer(r'.{0,50}intertwined.{0,60}', txt, re.IGNORECASE):
                            print(f"{f}: {m.group(0).replace(chr(10), ' ')}")
                            break
            except Exception:
                pass

