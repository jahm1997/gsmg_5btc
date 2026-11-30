with open('puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if "Phase 1" in l or "theseedisplanted" in l or "black_banking" in l:
        print(f"L{i+1}: {l.strip()[:140]}")

