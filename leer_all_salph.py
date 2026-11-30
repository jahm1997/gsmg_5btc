with open(r'puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
matches = [m.start() for m in re.finditer(r'\"id\":\s*\"salph-', txt)]
for idx in matches:
    print(txt[idx:idx+1200])
    print('='*50)

