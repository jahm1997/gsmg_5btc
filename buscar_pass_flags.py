with open('puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = list(re.finditer(r'openssl\s+enc\s+[^\n]+\n[^\n]+\n[^\n]+', text))
for m in matches:
    print(m.group(0))
    print('-'*50)

