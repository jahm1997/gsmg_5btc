with open('puzzles/gsmg_5btc/hj_docs_CREATOR-INTEL.md', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('Why <b>H8</b> is the load-bearing hint')
if pos != -1:
    print(text[pos:pos+1500])

