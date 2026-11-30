with open('puzzles/gsmg_5btc/experimento_198_arquitecto_precision_shabef_anstoo.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('Seven intertwined passwords')
if pos != -1:
    print(text[pos:pos+2500])

