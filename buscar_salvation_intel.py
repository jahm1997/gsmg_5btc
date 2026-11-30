with open('puzzles/gsmg_5btc/hj_docs_CREATOR-INTEL.md', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = list(re.finditer(r'.{0,50}(?:salphation|salvation).{0,60}', text, re.IGNORECASE))
print("Matches for salvation/salphation:", len(matches))
for m in matches:
    print(m.group(0).replace(chr(10), ' '))
    print('-'*50)

