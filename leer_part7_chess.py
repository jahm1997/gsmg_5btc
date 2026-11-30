with open('puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('Part 7')
if pos != -1:
    print(text[pos:pos+1500])

