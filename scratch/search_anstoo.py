import re
from pathlib import Path

docs = list(Path('.').glob('**/*.md'))
print("=== SEARCHING FOR ANSTOO AND FIRST HINT ===")
for p in docs:
    if 'node_modules' in str(p) or '.git' in str(p): continue
    try:
        t = p.read_text(encoding='utf-8', errors='ignore')
        for i, line in enumerate(t.splitlines(), 1):
            if any(k in line.lower() for k in ['anstoo', 'ans too', 'answer too', 'firsthint', 'first hint is your last command']):
                print(f"{p} L{i}: {line[:130]}")
    except:
        pass
