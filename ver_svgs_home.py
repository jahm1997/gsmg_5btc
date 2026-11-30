with open('puzzles/gsmg_5btc/gsmg_home.html', encoding='utf-8', errors='ignore') as f:
    text = f.read()

import re
svgs = re.findall(r'<svg.*?</svg>', text, re.DOTALL)
print(f"Total SVGs: {len(svgs)}")
for i, s in enumerate(svgs):
    print(f"\n=== SVG {i} ===")
    print(s[:500])

