with open('puzzles/gsmg_5btc/faed_100_percent_canonical_vic.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print("faed text length:", len(text))
# Let's search for potential words in faed text
words_found = []
import re
# Find any sequence of 4 or more uppercase letters that form common English words
with open('puzzles/gsmg_5btc/bip39_english.txt', 'r', encoding='utf-8') as f:
    bip39 = set(line.strip().upper() for line in f if line.strip())

for w in bip39:
    if len(w) >= 4 and w in text:
        words_found.append(w)

print(f"BIP39 words in faed ({len(words_found)}):")
print(", ".join(sorted(words_found)))

