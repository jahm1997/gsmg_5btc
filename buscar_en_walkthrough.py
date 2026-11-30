with open('puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if any(k in line.lower() for k in ['strategic', 'four by one', 'one by one', 'wake up', 'am i here', 'red line', 'red_']):
        print(f"L{i+1}: {line.strip()[:160]}")

