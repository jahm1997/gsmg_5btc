with open('puzzles/gsmg_5btc/gsmg_home.html', encoding='utf-8', errors='ignore') as f:
    text = f.read()

import re
svg = re.search(r'<svg class="fractures".*?</svg>', text, re.DOTALL)
if svg:
    print(svg.group(0))

