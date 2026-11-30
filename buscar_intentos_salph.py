import re

with open(r'puzzles/gsmg_5btc/hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

entries = re.findall(r'\{\s*"id":\s*"([^"]+)",\s*"phase":\s*"([^"]+)",\s*"category":\s*"([^"]+)"', txt)
print(f'Total intentos encontrados: {len(entries)}')

for aid, phase, cat in entries:
    if phase == 'salphaseion':
        print(f"[{aid}] {cat}")
