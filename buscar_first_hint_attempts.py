with open(r'puzzles/gsmg_5btc/hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
matches = [m.start() for m in re.finditer(r'our first hint is your last command', txt, re.IGNORECASE)]
print(f'Apariciones de "our first hint is your last command": {len(matches)}')
for pos in matches[:5]:
    start = txt.rfind('{\n  "id":', 0, pos)
    end = txt.find('\n },\n', pos)
    if start != -1 and end != -1:
        print("="*60)
        print(txt[start:end])

