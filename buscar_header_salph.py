with open('puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if "## SalPhaseIon" in l or "### SalPhaseIon" in l or "SalPhaseIon" in l and l.startswith("#"):
        print(f"Header at line {i+1}: {l.strip()}")

