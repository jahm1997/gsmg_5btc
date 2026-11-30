with open('puzzles/gsmg_5btc/gsmg_home.html', encoding='utf-8', errors='ignore') as f:
    text = f.read()

import re
m = re.findall(r'[^{}]*system-failure[^{}]*\{[^}]*\}', text, re.DOTALL)
for rule in m:
    print(rule.strip())

