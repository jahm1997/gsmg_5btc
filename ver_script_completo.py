with open('puzzles/gsmg_5btc/gsmg_home.html', encoding='utf-8', errors='ignore') as f:
    text = f.read()

idx = text.find('<script>')
print(text[idx:])

