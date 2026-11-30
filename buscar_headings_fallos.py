with open('puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'#+\s+.*Experimento\s+\d+.*', text)
print("Experimentos headings:", len(matches))
print(matches[-15:])

