with open('puzzles/gsmg_5btc/gsmg_home.html', encoding='utf-8', errors='ignore') as f:
    text = f.read()

import re
matches = re.findall(r'<[^>]*terminal__line[^>]*>', text)
for m in matches:
    print(m)

