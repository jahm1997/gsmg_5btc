with open('puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

pos = txt.find("unbalanced equation")
if pos != -1:
    print("=== EXTRACTO DE WALKTHROUGH.MD ===")
    print(txt[max(0, pos-300):min(len(txt), pos+1200)])

