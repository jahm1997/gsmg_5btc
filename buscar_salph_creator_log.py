with open('puzzles/gsmg_5btc/hj_docs_CREATOR-LOG.md', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = list(re.finditer(r'.{0,40}(?:salph|inner|salphaseion).{0,60}', text, re.IGNORECASE))
print("Matches in CREATOR-LOG:", len(matches))
for m in matches[:10]:
    print(m.group(0).replace(chr(10), ' '))
    print('-'*50)

