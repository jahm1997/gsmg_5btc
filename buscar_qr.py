import re

with open('puzzles/gsmg_5btc/hj_content_attempts.js', 'r', encoding='utf-8') as f:
    text = f.read()

pattern = r'"id":\s*"([^"]*qr[^"]*)"'
for m in re.finditer(pattern, text, re.IGNORECASE):
    print(m.group(1))

# Also search for 'incomplete' or 'crop' or 'crop' or '21'
print("--- Search for 21 ---")
for m in re.finditer(r'"id":\s*"([^"]*21[^"]*)"', text, re.IGNORECASE):
    print(m.group(1))

