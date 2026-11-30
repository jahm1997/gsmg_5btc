with open('puzzles/gsmg_5btc/frente_a_y_b_oraculos.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('ct_urlblob.txt')
if pos != -1:
    print(text[max(0, pos-100):min(len(text), pos+500)])

