with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.split('\n')
print("Total lines in solution_race.md:", len(lines))
for line in lines[-40:]:
    print(line)

