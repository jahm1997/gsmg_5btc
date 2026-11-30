import re, json

with open('puzzles/gsmg_5btc/hj_docs_CREATOR-INTEL.md', 'r', encoding='utf-8') as f:
    intel_txt = f.read()

with open('puzzles/gsmg_5btc/hj_docs_CREATOR-LOG.md', 'r', encoding='utf-8') as f:
    log_txt = f.read()

print("=== MENTIONS OF 'LUCY' IN CREATOR INTEL & LOG ===")
for txt, name in [(intel_txt, 'INTEL'), (log_txt, 'LOG')]:
    for m in re.finditer(r'.{0,60}lucy.{0,100}', txt, re.IGNORECASE):
        print(f"[{name}] {m.group(0).replace(chr(10), ' ')}")

print("\n=== MENTIONS OF 'FRIENDS' OR 'FRIEND' IN CREATOR INTEL & LOG ===")
for txt, name in [(intel_txt, 'INTEL'), (log_txt, 'LOG')]:
    for m in re.finditer(r'.{0,60}friend.{0,100}', txt, re.IGNORECASE):
        print(f"[{name}] {m.group(0).replace(chr(10), ' ')}")

