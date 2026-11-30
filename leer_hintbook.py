with open('puzzles/gsmg_5btc/hj_docs_CREATOR-INTEL.md', 'r', encoding='utf-8') as f:
    text = f.read()

p2 = text.find('BOOK II')
p3 = text.find('BOOK III')
if p2 != -1:
    end = p3 if p3 != -1 else p2 + 4000
    print(text[p2:end])

