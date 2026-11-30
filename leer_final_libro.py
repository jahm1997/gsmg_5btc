with open('puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'r', encoding='utf-8') as f:
    text = f.read()

print("File len:", len(text))
print("Last 1000 chars:\n", text[-1000:])

