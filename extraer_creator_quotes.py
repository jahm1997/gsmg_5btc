import os, re

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
fpath = os.path.join(BASE_DIR, 'hj_docs_CREATOR-LOG.md')

with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

keywords = ['yinyang', 'yin', 'yang', 'duality', 'cosmic', 'purple pill', 'better half', 'rabbit', 'nest']

lines = text.splitlines()
print(f"Total lines in CREATOR-LOG: {len(lines)}")

found_entries = []
for i, line in enumerate(lines):
    for kw in keywords:
        if re.search(r'\b' + re.escape(kw) + r'\b', line, re.IGNORECASE):
            # Grab context (surrounding lines)
            start = max(0, i-2)
            end = min(len(lines), i+3)
            snippet = "\n".join(lines[start:end])
            found_entries.append((i, kw, snippet))
            break

print(f"Found {len(found_entries)} relevant log entries.")
for idx, kw, snippet in found_entries:
    print(f"\n--- Line {idx} [keyword: {kw}] ---")
    print(snippet)

