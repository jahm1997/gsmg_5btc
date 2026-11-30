import urllib.request
import re

with open('puzzles/gsmg_5btc/faed_100_percent_canonical_vic.txt', 'r', encoding='utf-8') as f:
    text = f.read().upper()

# Let's inspect sliding windows of 4 to 8 letters
# Check known keywords
keywords = [
    "HERE", "EVEN", "SOVIET", "FOUR", "THEM", "POINT", "YIN", "HURRY", "WRITTEN",
    "KNOW", "HINT", "NOTE", "ENTER", "PASSWORD", "SHABEF", "ANSTOO", "COMMAND",
    "FIRST", "LAST", "YELLOW", "BLUE", "PRIME", "PRIMES", "MATRIX", "CHOICE",
    "WORDS", "BEFORE", "ARCHI", "SALPH", "SALVATION", "LUCY", "HALF", "BETTER",
    "TRUTH", "LIGHT", "DARK", "PEACE", "LOVE", "FREEDOM", "SECRET", "COSMIC",
    "DUALITY", "BALANCE", "CIRCLE", "SQUARE", "SPIRAL", "RABBIT", "HOLE"
]

print("Scanning faed for keywords:")
for kw in keywords:
    pos = 0
    found = []
    while True:
        idx = text.find(kw, pos)
        if idx == -1: break
        found.append(idx)
        pos = idx + 1
    if found:
        print(f"Keyword '{kw}': positions {found}")

