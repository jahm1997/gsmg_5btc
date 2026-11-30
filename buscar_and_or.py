with open('puzzles/gsmg_5btc/hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
pos = 0
found_and_or = []
while True:
    p = txt.lower().find('and/or', pos)
    if p == -1: break
    found_and_or.append(p)
    pos = p + 6

print(f'Menciones de and/or: {len(found_and_or)}')
for p in found_and_or[:4]:
    start = txt.rfind('{\n  "id":', 0, p)
    end = txt.find('\n },\n', p)
    print("="*60)
    print(txt[start:start+500])

