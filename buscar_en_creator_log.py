with open('puzzles/gsmg_5btc/hj_docs_CREATOR-LOG.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines in CREATOR-LOG: {len(lines)}")

import re
terms = ["close friends", "better half", "yingyang", "yinyang", "salphaseion", "first hint", "last command", "42", "door", "front of your eyes"]

for term in terms:
    matches = []
    for i, line in enumerate(lines):
        if re.search(r'\b' + re.escape(term) + r'\b', line, re.I):
            matches.append((i+1, line.strip()))
    print(f"\n=== Term: '{term}' ({len(matches)} occurrences) ===")
    for lno, text in matches[:5]:
        print(f"  L{lno}: {text}")

