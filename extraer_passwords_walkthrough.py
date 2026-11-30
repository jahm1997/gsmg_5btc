import re

with open('puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8') as f:
    text = f.read()

# Find all passwords and confirmed keys in walkthrough
print("=== PASSWORDS IN WALKTHROUGH ===")
matches = re.findall(r'(?:password|key|passphrase|preimage)[:\s=]+`([^`]+)`', text, re.IGNORECASE)
for m in set(matches):
    if len(m) > 3 and not m.startswith('http') and not m.startswith('assets'):
        print(f"Token: {m}")

