with open('puzzles/gsmg_5btc/gsmg_home.html', encoding='utf-8', errors='ignore') as f:
    text = f.read()

idx = text.find('SYSTEM FAILURE')
print("=== ALREDEDOR DE 'SYSTEM FAILURE' (idx 33220) ===")
print(text[max(0, idx - 800):min(len(text), idx + 1500)])

