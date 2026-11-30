with open('puzzles/gsmg_5btc/theseedisplanted.html', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

print("theseedisplanted.html len:", len(text))
print("="*60)
print(text[:2000])
print("="*60)

