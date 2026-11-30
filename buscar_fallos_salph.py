with open('puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = list(re.finditer(r'salph_inner', text, re.I))
print("Total occurrences of salph_inner in EL_GRAN_LIBRO:", len(matches))
for m in matches[:5]:
    p = m.start()
    print(text[max(0, p-100):min(len(text), p+300)])
    print('-'*50)

