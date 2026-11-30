with open('puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('## Experimento 115')
if pos == -1: pos = text.find('Experimento 115')
if pos == -1: pos = text.find('Experimento 120')
print(text[pos:pos+2500])

