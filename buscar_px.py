import os, re

for root, dirs, files in os.walk('puzzles/gsmg_5btc'):
    for f in files:
        if f.endswith(('.py', '.md', '.txt', '.js')):
            p = os.path.join(root, f)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as fl:
                    txt = fl.read()
                    if 'f4d1bbd9' in txt.lower():
                        print(f"Found P_X in {f}")
            except Exception:
                pass

