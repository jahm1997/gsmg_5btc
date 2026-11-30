import os, re

for root, dirs, files in os.walk('puzzles/gsmg_5btc'):
    for f in files:
        if f.endswith(('.py', '.md', '.txt', '.js')):
            p = os.path.join(root, f)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as fl:
                    txt = fl.read()
                    if '17ucy1' in txt or 'lucy' in txt.lower():
                        for m in re.finditer(r'.{0,40}(?:17ucy1|lucy).{0,60}', txt, re.IGNORECASE):
                            line = m.group(0).replace('\n', ' ')
                            if any(k in p.lower() for k in ['walkthrough', 'genesis', 'intel', 'attempt', 'lucy']):
                                print(f"{f}: {line}")
                                break
            except Exception:
                pass

