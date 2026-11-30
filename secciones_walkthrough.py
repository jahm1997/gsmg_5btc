import re

with open('puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if l.startswith('#'):
        print(f"Line {i+1}: {l.strip()}")

