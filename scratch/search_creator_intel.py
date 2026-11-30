import re
from pathlib import Path

docs = ['hj_docs_CREATOR-INTEL.md', 'hj_docs_WALKTHROUGH.md']
keywords = ['salph', 'cosmic', 'faed', 'dbbi', 'yinyang', 'salvation', 'rabbit', 'zeroed', '8000', '8446', 'pi', 'bacon']

for doc in docs:
    p = Path(doc)
    if not p.exists():
        print(f"File not found: {doc}")
        continue
    text = p.read_text(encoding='utf-8', errors='ignore')
    print(f'=== {doc} (Total lines: {len(text.splitlines())}) ===')
    matches = 0
    for line_num, line in enumerate(text.splitlines(), 1):
        if any(re.search(r'\b' + re.escape(kw) + r'\b', line, re.IGNORECASE) for kw in keywords):
            print(f'{line_num}: {line.strip()[:140]}')
            matches += 1
            if matches > 50:
                print("... truncated matches ...")
                break
