with open('puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('p32_trailing')
if pos != -1:
    print(text[pos:pos+2500])

