with open('puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('ct_urlblob.txt')
if pos != -1:
    print(text[max(0, pos-100):min(len(text), pos+400)])

