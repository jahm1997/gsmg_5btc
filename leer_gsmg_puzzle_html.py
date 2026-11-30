with open('puzzles/gsmg_5btc/gsmg_puzzle.html', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

print("gsmg_puzzle.html len:", len(text))
print("="*60)
print(text[:2000])
print("="*60)

