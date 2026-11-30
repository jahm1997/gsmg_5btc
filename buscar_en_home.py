with open('puzzles/gsmg_5btc/gsmg_home.html', encoding='utf-8', errors='ignore') as f:
    text = f.read()

print('Length of gsmg_home.html:', len(text))
for query in ['SYSTEM FAILURE', 'system failure', '15286', 'The lights are off', 'Follow the white rabbit', 'rabbit']:
    idx = text.find(query)
    print(f'Query "{query}": found at index {idx}')

