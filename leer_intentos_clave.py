import re, json

with open(r'puzzles/gsmg_5btc/hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

target_ids = [
    'gsmg-the-two-final-blocks-are-lists-not-numbers',
    'gsmg-enter-token-is-the-openssl-line-break',
    'salph-inner-exhaustive-self-verifying-attack',
    'reconstruct-salph-inner-blob-stray-z-enter-binary',
    'dbbi-faed-exhaustive-decode-ic-characterization'
]

for tid in target_ids:
    pos = txt.find(f'"id": "{tid}"')
    if pos != -1:
        end_pos = txt.find('\n },\n', pos)
        if end_pos == -1: end_pos = pos + 2500
        print("="*60)
        print(f"INTENTO: {tid}")
        print("="*60)
        print(txt[pos:end_pos])

