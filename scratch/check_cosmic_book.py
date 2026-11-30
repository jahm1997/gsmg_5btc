import os, sys, re, base64, hashlib
from pathlib import Path

# Search in the repo for all references to "Cosmic Duality" book
print("=== REFERENCES TO COSMIC DUALITY BOOK ===")
for p in Path('.').glob('**/*.md'):
    if 'node_modules' in str(p) or '.git' in str(p): continue
    try:
        txt = p.read_text(encoding='utf-8', errors='ignore')
        for i, line in enumerate(txt.splitlines(), 1):
            if 'cosmic duality' in line.lower() or 'mysteries of the unknown' in line.lower():
                print(f"{p} L{i}: {line[:130]}")
    except Exception as e:
        pass

# Also check assets/walkthrough/hints for images of the book
book_assets = list(Path('.').glob('**/cosmic*')) + list(Path('.').glob('**/*book*'))
print("\n=== BOOK ASSETS ===")
for b in book_assets:
    print(b)
