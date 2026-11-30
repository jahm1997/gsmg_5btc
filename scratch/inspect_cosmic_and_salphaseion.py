import os, sys, re, base64, hashlib
from pathlib import Path

docs = ['hj_docs_CREATOR-INTEL.md', 'hj_docs_WALKTHROUGH.md']
keywords = ['salph', 'cosmic', 'faed', 'dbbi', 'yinyang', 'salvation', 'rabbit', 'zeroed', '8000', '8446', 'pi', 'bacon']

print("=== 1. CLUE SEARCH IN AUTHOR INTEL ===")
for doc in docs:
    p = Path(doc)
    if not p.exists(): continue
    text = p.read_text(encoding='utf-8', errors='ignore')
    print(f"\n--- {doc} ---")
    for i, line in enumerate(text.splitlines(), 1):
        for kw in keywords:
            if re.search(r'\b' + re.escape(kw) + r'\b', line, re.IGNORECASE):
                print(f"L{i}: {line.strip()[:150]}")
                break

print("\n=== 2. CT_COSMIC ANALYSIS ===")
cosmic_p = Path('ct_cosmic.txt')
if cosmic_p.exists():
    raw_c = cosmic_p.read_bytes()
    clean_c = b"".join(raw_c.split())
    try:
        dec_c = base64.b64decode(clean_c)
        print(f"ct_cosmic raw bytes: {len(raw_c)}, b64 length: {len(clean_c)}, decoded bytes: {len(dec_c)}")
        print(f"Header: {dec_c[:16]} (Magic: {dec_c[:8]}, Salt: {dec_c[8:16].hex()})")
        print(f"Payload length: {len(dec_c) - 16} bytes (mod 16: {(len(dec_c) - 16) % 16})")
    except Exception as e:
        print(f"ct_cosmic decode error: {e}")

print("\n=== 3. CT_SALPHASEION ANALYSIS ===")
salph_p = Path('ct_salphaseion.txt')
if salph_p.exists():
    raw_s = salph_p.read_bytes()
    clean_s = b"".join(raw_s.split())
    try:
        dec_s = base64.b64decode(clean_s)
        print(f"ct_salphaseion raw bytes: {len(raw_s)}, b64 length: {len(clean_s)}, decoded bytes: {len(dec_s)}")
        print(f"Header: {dec_s[:16]} (Magic: {dec_s[:8]}, Salt: {dec_s[8:16].hex()})")
        print(f"Payload length: {len(dec_s) - 16} bytes (mod 16: {(len(dec_s) - 16) % 16})")
    except Exception as e:
        print(f"ct_salphaseion decode error: {e}")
