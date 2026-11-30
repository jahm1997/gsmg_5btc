with open('puzzles/gsmg_5btc/hj_docs_CREATOR-INTEL.md', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('feeling of the phase')
if pos != -1:
    print(text[max(0, pos-200):min(len(text), pos+400)])

