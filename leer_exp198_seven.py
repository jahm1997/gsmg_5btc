with open('puzzles/gsmg_5btc/experimento_198_arquitecto_precision_shabef_anstoo.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('seven = [')
if pos == -1: pos = text.find('seven')
print(text[pos:pos+2000])

