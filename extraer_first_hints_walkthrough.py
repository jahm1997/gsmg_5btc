import re

files = [
    "puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md",
    "puzzles/gsmg_5btc/hj_docs_CREATOR-INTEL.md",
    "puzzles/gsmg_5btc/README.md",
]

patterns = [
    r'(?i)hint\s*1\b[^\n]*',
    r'(?i)first\s*hint\b[^\n]*',
    r'(?i)phase\s*1\b[^\n]*',
    r'(?i)last\s*command\b[^\n]*',
    r'(?i)theseedisplanted[^\n]*',
    r'(?i)theflowerblossoms[^\n]*',
    r'(?i)warning[^\n]*',
]

hints_found = set()

for fn in files:
    try:
        with open(fn, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        print(f"File {fn}: {len(lines)} lines")
        for line in lines:
            line_str = line.strip()
            for p in patterns:
                if re.search(p, line_str):
                    hints_found.add(line_str)
    except Exception as e:
        print(f"Error reading {fn}: {e}")

print(f"\nTotal lines matched: {len(hints_found)}")
for h in sorted(hints_found)[:40]:
    print(f"  {h[:100]}")

