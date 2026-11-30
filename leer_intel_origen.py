with open('puzzles/gsmg_5btc/hj_docs_CREATOR-INTEL.md', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('yellowblueprimes matrixsumlist')
if pos != -1:
    print(text[max(0, pos-400):min(len(text), pos+600)])

