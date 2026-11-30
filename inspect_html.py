import re

with open('puzzles/gsmg_5btc/sowut.html', 'r', encoding='utf-8') as f:
    text = f.read()

print("Length of sowut.html:", len(text))
scripts = re.findall(r'<script.*?</script>', text, re.DOTALL)
print(f"Scripts count: {len(scripts)}")
for i, s in enumerate(scripts):
    print(f"--- Script {i} (len {len(s)}) ---")
    print(s[:500])

