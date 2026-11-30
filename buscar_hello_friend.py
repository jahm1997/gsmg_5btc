with open('puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = list(re.finditer(r'hello friend', text, re.I))
print("Occurrences of 'hello friend':", len(matches))
for m in matches:
    p = m.start()
    print(text[max(0, p-100):min(len(text), p+300)])
    print('-'*50)

