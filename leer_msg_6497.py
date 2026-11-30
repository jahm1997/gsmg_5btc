with open('puzzles/gsmg_5btc/hj_docs_CREATOR-LOG.md', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('6497')
if pos != -1:
    print(text[max(0, pos-100):min(len(text), pos+400)])

